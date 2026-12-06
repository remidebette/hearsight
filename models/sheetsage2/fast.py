"""SheetSage2's constrained decoding, faster, for the live corrector (models/sheetsage2/live_worker.py).

SheetSage2 writes its events token by token under a grammar (generation_sheetsage2.constrained_prompt_generate): each
token is one pass of the 6-layer BART decoder, whose time goes to cross-attention from that one token to the ~7,500
frames of the 300 s window. The live corrector decodes every second from the events committed 8 s back, so each step
re-decodes about 7 s the step before already decoded. Here the previous step's tokens are the draft of speculative
decoding (Leviathan et al. 2023; drafts copied from earlier text, as prompt lookup decoding): the decoder checks up to
24 guesses in one pass and keeps those it agrees with, under the same grammar: 10-20 passes a step instead of
~60. The same tokens on 97% of steps; the others differ by a near tie rounded the other way, and the chords score
the same (models/sheetsage2/PLAN.md, Speed).

Tried and dropped (PLAN.md): one decoder step as a CUDA graph (slower: the decoder is bound by the GPU's attention, not
by Python), grammar masks cached per state (2%), the encoder on the heard audio only, without the silence the model
was trained to see (faster, chords worse).

    prev = (tokens.tolist(), prefix_len, start)       # after each step
    draft = shifted_draft(*prev[:2], tokenizer, start_now - prev[2])
    tokens = speculative_generate(model, gen, memory, prompts, max_len, prefix, stop_s, draft)
"""

import torch


def shifted_draft(tokens, prefix_len, tokenizer, shift_s):
    """The tokens a step generated (after its prefix), as a draft for a step whose window starts shift_s later: time
    tokens count from the window start, so they move back by shift_s; times that fall out of range are dropped."""
    shift = round(shift_s * tokenizer.time_hz)
    out = []
    for x in tokens[prefix_len:]:
        x = int(x)
        if tokenizer.time_token_start <= x < tokenizer.time_token_end:
            x -= shift
            if not tokenizer.time_token_start <= x < tokenizer.time_token_end:
                continue
        if x != tokenizer.eos_token:
            out.append(x)
    return out


def _crop(cache, n):
    """The decoder's cache cut to its first n self-attention positions (cross-attention kept)."""
    if hasattr(cache, "crop"):
        cache.crop(n)
        return cache
    return tuple((k[:, :, :n], v[:, :, :n], *rest) for k, v, *rest in cache)


@torch.inference_mode()
def speculative_generate(model, gen, memory, prompts, max_len, prefix_tokens=None, stop_time_seconds=None,
                         draft=(), k=24, stats=None):
    """As gen.constrained_prompt_generate (batch 1, greedy, same grammar and stop), checking guesses from `draft` (the
    previous step's tokens, shifted_draft) up to k at a time in one decoder pass, keeping those the model agrees with.

    Each round feeds the last token not yet in the cache followed by the guesses that continue the output's last
    tokens in the draft (longest match of 3, 2, 1 tokens, nearest after the last match); the logits of every position
    are masked by the grammar stepped along, and tokens are emitted until one differs from the guess. Exact up to the
    attention kernels: k+1 queries at once round differently from one, so a near tie can go the other way (counted
    with --check in the simulation)."""
    tok = model.tokenizer
    prefix = list(prefix_tokens) if prefix_tokens is not None else tok.prompt_prefix(prompts)
    if prefix[-1] == tok.eos_token:
        prefix = prefix[:-1]
    state = gen.PromptGrammarState(tok)
    for x in prefix[prefix.index(tok.out_token) + 1:]:
        state.update(x)
    index = {}
    for n in (3, 2, 1):
        for i in range(len(draft) - n + 1):
            index.setdefault(tuple(draft[i:i + n]), []).append(i + n)
    device = memory.device
    with gen.inference_autocast(device, torch.bfloat16):
        _, cache = model.decode(memory, torch.tensor([prefix[:-1]], device=device), use_cache=True)
    out, cached, at = list(prefix), len(prefix) - 1, 0
    rounds = guessed = kept = 0
    while len(out) < max_len:
        guess = []
        for n in (3, 2, 1):
            ends = index.get(tuple(out[-n:]))
            if ends:
                after = [e for e in ends if e >= at]
                at = after[0] if after else ends[-1]
                guess = list(draft[at:at + min(k, max_len - len(out) - 1)])
                break
        inp = torch.tensor([[out[-1], *guess]], device=device)
        with gen.inference_autocast(device, torch.bfloat16):
            logits, cache = model.decode(memory, inp, use_cache=True, past_key_values=cache)
        logits = logits[0].float().cpu()
        rounds, guessed = rounds + 1, guessed + len(guess)
        finished = False
        for i in range(len(guess) + 1):
            x = int(logits[i].masked_fill(~state.allowed("cpu"), float("-inf")).argmax())
            out.append(x)
            finished = state.update(x)
            if (not finished and stop_time_seconds is not None and tok.time_token_start <= x < tok.time_token_end
                    and tok.token_to_time_id(x) / tok.time_hz >= stop_time_seconds):
                out.append(tok.eos_token)
                finished = True
            if finished or i == len(guess) or x != guess[i]:
                break
            kept += 1
            at += 1
        if finished:
            break
        cached += i + 1
        cache = _crop(cache, cached)
    if out[-1] != tok.eos_token:
        out.append(tok.eos_token)
    if stats is not None:
        stats.update(rounds=stats.get("rounds", 0) + rounds, guessed=stats.get("guessed", 0) + guessed,
                     kept=stats.get("kept", 0) + kept)
    return torch.tensor(out, dtype=torch.long)

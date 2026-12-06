"""YourMT3+ decoding replayed as a CUDA graph: the same tokens, ~5x less time per window.

YourMT3+ writes its notes token by token: ~42 decoder steps per 2.048 s window, each running
8 T5 layers for the 13 instrument channels at once. A step took ~7.5 ms however many channels it
decoded: the time goes to launching ~hundreds of small GPU operations from Python, not to the
arithmetic. Here one step is written with fixed shapes and recorded once as a CUDA graph, then
replayed:
  - the self-attention keys and values go into a cache allocated for the longest output (256
    tokens), at the step's position; later positions are masked (-inf before the softmax, so
    they weigh exactly 0, as if they weren't there);
  - the cross-attention keys and values (from the audio encoding) are computed once per window;
  - position (sinusoidal table row), token in and token out live in fixed tensors the graph
    reads and writes, so a replay needs no Python per layer.
The layers are the model's own modules (weights, norms, the gated-GELU feed-forward), run under
the same fp16 autocast as models/yourmt3/run.py. Decoding stops once every channel has written
<eos> (checked every 8 steps), and tokens after a channel's <eos> become padding, as the
original loop does (models/yourmt3/space/amt/src/model/t5mod_helper.py).

    dec = GraphDecoder(model)          # model from models/yourmt3/run.py load()
    pred = dec.decode(audio)           # (1, 13, n) int array, like model.inference()
"""

import numpy as np
import torch

EOS, PAD, START = 1, 0, 0


class GraphDecoder:
    def __init__(self, model, check_every=8, compile=False):
        """`compile`: the step compiled (torch.compile, kernels picked by timing them) before it is recorded: its
        ~120 small operations fused into fewer, a window ~30% faster under Linux (needs Triton; ~25 s the first
        time, then cached). The fp16 sums are grouped differently, so ~1% of tokens differ."""
        self.model = model
        if compile:
            self._step = torch.compile(self._step, dynamic=False, mode="max-autotune-no-cudagraphs")
        self.blocks = model.decoder.decoder.block
        attn = self.blocks[0].layer[0].SelfAttention
        self.heads, self.dh = attn.n_heads, attn.key_value_proj_dim
        self.length = model.max_total_token_length
        self.check_every = check_every
        self.graph = None

    @torch.no_grad()
    def _encode(self, x):
        m = self.model
        h = m.pre_encoder(m.spectrogram(x))
        return m.pre_decoder(m.encoder(inputs_embeds=h)["last_hidden_state"])  # (1, C, T, D)

    def _allocate(self, enc):
        dev, (_, c, t, _) = enc.device, enc.shape
        self.n, H, dh, L = c, self.heads, self.dh, self.length
        kv = lambda tl: [torch.zeros((c, H, tl, dh), dtype=torch.float16, device=dev) for _ in self.blocks]
        self.k, self.v, self.ck, self.cv = kv(L), kv(L), kv(t), kv(t)
        self.tok = torch.zeros((c, 1), dtype=torch.long, device=dev)
        self.pos = torch.zeros(1, dtype=torch.long, device=dev)
        self.out = torch.zeros((c, L), dtype=torch.long, device=dev)
        self.steps = torch.arange(L, device=dev).view(1, 1, 1, L)
        self.pe = self.model.decoder.decoder.additive_pe.weight[:L].to(dev)  # (L, D) sinusoidal table

    def _heads(self, x):  # (N, T, H*dh) -> (N, H, T, dh)
        return x.view(x.shape[0], -1, self.heads, self.dh).transpose(1, 2)

    def _attend(self, q, k, v, mask=None):
        s = torch.matmul(q, k.transpose(2, 3))  # T5: no 1/sqrt(d) scaling
        if mask is not None:
            s = s + mask
        p = torch.softmax(s.float(), dim=-1).type_as(s)
        o = torch.matmul(p, v)  # (N, H, 1, dh)
        return o.transpose(1, 2).reshape(o.shape[0], 1, self.heads * self.dh)

    def _step(self):
        m, n = self.model, self.n
        x = m.embed_tokens(self.tok) + self.pe.index_select(0, self.pos).unsqueeze(0)  # (N, 1, D)
        mask = torch.where(self.steps <= self.pos, 0.0, float("-inf")).to(torch.float16)
        for i, blk in enumerate(self.blocks):
            sa, ca, ff = blk.layer[0], blk.layer[1], blk.layer[2]
            a = sa.SelfAttention
            h = sa.layer_norm(x)
            q, k, v = self._heads(a.q(h)), self._heads(a.k(h)), self._heads(a.v(h))
            self.k[i].index_copy_(2, self.pos, k.to(torch.float16))
            self.v[i].index_copy_(2, self.pos, v.to(torch.float16))
            x = x + a.o(self._attend(q, self.k[i], self.v[i], mask))
            c = ca.EncDecAttention
            x = x + c.o(self._attend(self._heads(c.q(ca.layer_norm(x))), self.ck[i], self.cv[i]))
            x = x + ff.DenseReluDense(ff.layer_norm(x))
        logits = m.lm_head(m.decoder.decoder.final_layer_norm(x))  # (N, 1, V)
        nxt = logits.argmax(-1)  # (N, 1)
        self.out.index_copy_(1, self.pos, nxt)
        self.tok.copy_(nxt)
        self.pos.add_(1)

    @torch.no_grad()
    def _prefill(self, enc):
        """Cross-attention keys/values of this window, and the start of the output."""
        e = enc[0]  # (C, T, D)
        for i, blk in enumerate(self.blocks):
            c = blk.layer[1].EncDecAttention
            self.ck[i].copy_(self._heads(c.k(e)))
            self.cv[i].copy_(self._heads(c.v(e)))
        self.tok.fill_(START)
        self.pos.zero_()
        self.out.fill_(PAD)

    @torch.no_grad()
    def decode(self, audio):
        x = torch.from_numpy(np.asarray(audio, np.float32)).view(1, 1, -1).to("cuda")
        with torch.autocast("cuda", dtype=torch.float16):
            enc = self._encode(x)
            if self.graph is None:
                self._allocate(enc)
                self._prefill(enc)
                side = torch.cuda.Stream()
                side.wait_stream(torch.cuda.current_stream())
                with torch.cuda.stream(side):
                    for _ in range(3):  # warm up (allocator, kernels) before recording
                        self._step()
                torch.cuda.current_stream().wait_stream(side)
                self.graph = torch.cuda.CUDAGraph()
                with torch.cuda.graph(self.graph):
                    self._step()
            self._prefill(enc)
            done = 0
            while done < self.length:
                for _ in range(min(self.check_every, self.length - done)):
                    self.graph.replay()
                done += self.check_every
                if bool((self.out[:, :done] == EOS).any(dim=1).all()):
                    break
        out = self.out[:, :min(done, self.length)].cpu().numpy()
        for row in out:  # after a channel's <eos>: padding, as the original loop does
            ends = np.nonzero(row == EOS)[0]
            if len(ends):
                row[ends[0] + 1:] = PAD
        return out[None]  # (1, C, n)

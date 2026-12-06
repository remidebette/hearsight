// The elements' manifest (custom-elements.json, committed, written by `npm run manifest` from
// custom-elements-manifest.config.mjs): the analyzer run again now gives the same manifest, so a change to an element's
// properties, events, slots, parts or tokens without `npm run manifest` fails here; and the manifest says what the
// elements' comments say: their tags, their six parts, the slots, the events, the tokens they read (tokens.css).
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, test } from "vitest";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const CLI = join(ROOT, "node_modules", "@custom-elements-manifest", "analyzer", "cem.js");
const read = (file) => JSON.parse(readFileSync(file, "utf8"));
const kept = read(join(ROOT, "custom-elements.json"));
const element = (tag) => kept.modules.flatMap((m) => m.declarations || []).find((d) => d.tagName === tag);
const PARTS = ["title", "pads", "bar", "legend", "gear", "settings"];
const EVENTS = ["settings-change", "pad0-move", "shape-change"];

describe("the elements' manifest", () => {
  test("is what the analyzer writes now (else: npm run manifest)", () => {
    mkdirSync(join(ROOT, "out"), { recursive: true });
    const out = mkdtempSync(join(ROOT, "out", "manifest-"));
    try {
      execFileSync(process.execPath, [CLI, "analyze", "--quiet", "--outdir", out.slice(ROOT.length + 1)], { cwd: ROOT, stdio: "pipe" });
      expect(read(join(out, "custom-elements.json"))).toEqual(kept);
    } finally {
      rmSync(out, { recursive: true, force: true });
    }
  }, 60000);

  test("names the three elements, their parts, slots, events and tokens", () => {
    const view = element("exquis-view"), panel = element("instrument-panel"), piano = element("piano-view");
    expect(view && panel && piano).toBeTruthy();
    expect(view.cssParts.map((p) => p.name)).toEqual(PARTS);
    expect(piano.cssParts.map((p) => p.name)).toEqual(PARTS);   // the same parts: a page styles either view alike
    expect(panel.cssParts.map((p) => p.name)).toEqual([...PARTS, "choose"]);
    expect(piano.slots.map((s) => s.name)).toEqual(["caption", "below-bar"]);   // no room for the Exquis's switches
    expect(view.slots.map((s) => s.name)).toEqual(["caption", "bar", "below-bar", "settings"]);
    expect(panel.slots.map((s) => s.name)).toEqual(["caption", "below-bar"]);
    expect(view.events.map((e) => e.name)).toEqual(EVENTS);
    expect(panel.events.map((e) => e.name)).toEqual(["instrument-change", ...EVENTS, "device-key"]);   // its own (dispatched in its code: first), the view's, the host's
    // each view's tokens: every custom property its styles read, each one in tokens.css
    const tokens = readFileSync(join(ROOT, "hearsight", "webui", "tokens.css"), "utf8");
    for (const [el, file] of [[view, "exquis_view.js"], [piano, "piano_view.js"]]) {
      const styles = readFileSync(join(ROOT, "hearsight", "webui", file), "utf8").match(/const STYLES = css`([\s\S]*?)`;/)[1];
      const read_ = [...new Set([...styles.matchAll(/var\((--[a-z-]+)/g)].map((m) => m[1]))].filter((v) => v !== "--a" && v !== "--turn");
      expect(el.cssProperties.map((p) => p.name).sort(), file).toEqual(read_.sort());
      for (const v of read_) expect(tokens).toMatch(new RegExp(`${v}:`));
      expect(el.cssProperties.every((p) => p.description)).toBe(true);
    }
  });
});

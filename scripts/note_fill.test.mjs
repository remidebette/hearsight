// A sounding note's fill (hearsight/webui/util.js noteLevel, the live page's and the guides' one rule): struck nearly
// full (a little less for a soft hit), dimmed towards half while held, never brighter while it sounds, faded out
// linearly over FILL.release after its end, from when the page learnt of the end.
import { describe, expect, it } from "vitest";
import { noteLevel, attackPeak, FILL } from "../hearsight/webui/util.js";

describe("noteLevel", () => {
  const n = { seen: 10, off: null, vel: 110 };
  it("is struck at its peak and dims towards the held level while it sounds", () => {
    expect(noteLevel(n, 10)).toBeCloseTo(attackPeak(n));
    expect(attackPeak({ vel: 40 })).toBeLessThan(attackPeak(n));
    const ts = [10, 10.2, 10.5, 11, 13, 30];
    const levels = ts.map((t) => noteLevel(n, t));
    levels.slice(1).forEach((l, i) => expect(l).toBeLessThan(levels[i]));
    expect(levels.at(-1)).toBeCloseTo(FILL.hold);
  });
  it("fades out over the release after its end, then is 0", () => {
    const ended = { ...n, off: 12 }, at = noteLevel(n, 12);
    expect(noteLevel(ended, 12)).toBeCloseTo(at);
    expect(noteLevel(ended, 12 + FILL.release / 2)).toBeCloseTo(at / 2);
    expect(noteLevel(ended, 12 + FILL.release)).toBe(0);
    expect(noteLevel({ ...ended, offSeen: 12.1 }, 12.1 + FILL.release / 2)).toBeCloseTo(noteLevel(n, 12.1) / 2);   // from when the end was learnt
  });
});

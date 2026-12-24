// @vitest-environment happy-dom
// The Jazz tab (docs/jazz.html) in happy-dom: what "Guide tones only" plays in figure J1, the root low under the
// chord's guide tones, a chord with one guide tone too (a triad's third, a sus chord's fourth: its root was dropped).
// What the figures are is checked against the Python by scripts/guide_page_test.py.
import { describe, expect, it } from "vitest";
import * as Theory from "../hearsight/webui/theory.js";
import { openPage } from "./guide_page.mjs";

describe("guide tones only (jazz.html, figure J1)", () => {
  it("plays every chord of every progression with its root under its guide tones", () => {
    const heard = openPage("jazz.html");
    document.querySelector('#sc-view [data-view="guides"]').click();
    let lone = 0;
    Theory.PROGRESSIONS.forEach((p, i) => {
      document.querySelector(`#sc-presets [data-preset="${i}"]`).click();
      const chords = Theory.progression(p, 0);
      // Next, all the way round: the second chord first, the first one last
      [...chords.slice(1), chords[0]].forEach((c) => {
        heard.struck.length = 0;
        document.getElementById("sc-next").click();
        const guides = Theory.guideTones(c), got = heard.struck[0];
        lone += guides.length === 1;
        expect(got.map(Theory.pc), `${p.name}, ${c}`).toEqual([c[0], ...guides]);
        expect(got[0]).toBeLessThan(Math.min(...got.slice(1)));
      });
    });
    expect(lone).toBeGreaterThan(0);   // the case this is for
  });
});

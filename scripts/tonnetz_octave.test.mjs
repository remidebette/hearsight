// @vitest-environment happy-dom
// The Tonnetz game's progressions (docs/tonnetz.html), as its lesson plays them: each chord's root in the octave from the IV under home
// to the III above it (Theory.outOfOctave), whatever chord came before. The sketchpad's: scripts/sketch_page_test.py.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import * as T from "../hearsight/webui/theory.js";
import { openPage } from "./guide_page.mjs";

describe("the octave of a chord on the Tonnetz", () => {
  beforeEach(() => {
    localStorage.clear(); vi.useFakeTimers();
    // happy-dom has no Option constructor, which the page fills its menus with
    vi.stubGlobal("Option", function (text, value) { return Object.assign(document.createElement("option"), { textContent: text, value }); });
  });
  afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

  it("is one octave, F3 to E4 in C", () => {
    expect([-8, -7, -2, 0, 4, 5, 10, -14].map(T.outOfOctave)).toEqual([1, 0, 0, 0, 0, 1, 6, 7]);
  });

  it("keeps the G (V) of the lesson's C G Am F under its C (I)", () => {
    localStorage.setItem("hearsight.game", JSON.stringify({ levels: Object.fromEntries(["quiz-1", "quiz-2", "quiz-3"].map((id) => [id, { done: true }])) }));
    const heard = openPage("tonnetz.html", { search: "#progression" });
    vi.advanceTimersByTime(8000);
    expect(heard.struck).toEqual([[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]);
  });
});

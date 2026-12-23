// @vitest-environment happy-dom
// An empty sketch on the page (docs/sketch.html, Start empty): the key kept and every chord gone, Undo bringing them back, a
// first chord or a loop to begin from, the parts of the page that read a loop hidden until there is one, and nothing
// played or lost on the way. What is offered (S.firstChords, S.examples) is checked against the Python by
// scripts/sketch_page_test.py.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { openPage } from "./guide_page.mjs";

const open = (search = "") => openPage("sketch.html", { search, scripts: ["next_counts.js", "sketch_music.js"] });
const $ = (sel) => document.querySelector(sel);
const all = (sel) => [...document.querySelectorAll(sel)];
const line = () => $("#sk-export").value;
const type = (text) => { $("#sk-typed").value = text; $("#sk-typed-use").click(); };
const first = (name) => all("#sk-start [data-first]").find((b) => b.firstChild.textContent.trim() === name);
const shown = () => ["try", "inside", "ear", "colour", "section", "moves", "readings", "waits"].filter((id) => !$("#" + id).hidden);
const kept = () => JSON.parse(localStorage.getItem("transcriptor.sketchSections"));

describe("an empty sketch (sketch.html)", () => {
  beforeEach(() => { localStorage.clear(); vi.useFakeTimers(); });
  afterEach(() => { vi.useRealTimers(); });

  it("takes every chord out, keeps the key, and Undo brings them back", () => {
    open();
    type("A minor: Am F C G");
    expect($("#sk-start").hidden).toBe(true);
    $("#sk-clear").click();
    expect(line()).toBe("A minor: ");
    expect($("#sk-start").hidden).toBe(false);
    expect($("#sk-start-say").textContent).toMatch(/A minor.*Am \(i\)/);
    expect(["#sk-once", "#sk-loop", "#sk-clear", "#sk-midi", "#sk-save"].map((s) => $(s).disabled)).toEqual(Array(5).fill(true));
    expect(shown()).toEqual([]);
    expect($('.toc a[href="#waits"]').closest("li").hidden).toBe(true);
    expect(all("#sk-svg .tr").length).toBeGreaterThan(50);   // the map stays, to tap a first chord on
    $("#sk-undo").click();
    expect(line()).toBe("A minor: Am F C G");
    expect(shown().length).toBe(8);
  });

  it("stays empty after a reload, beside the other sections", () => {
    open();
    $("#sk-sec-add").click();
    $("#sk-clear").click();
    expect(kept().map((s) => s.sketch.chords.length)).toEqual([4, 0]);
    open();
    expect($("#sk-start").hidden).toBe(false);
    $('#sk-secs [data-sec="0"]').click();
    expect(line()).toBe("C major: C Am F G");
    expect($("#os-joins").textContent).toBe("");   // no join with a section of no chord
  });

  it("begins with a chord other than home, then says where songs go next", () => {
    const heard = open();
    $("#sk-clear").click();
    expect(first("F").textContent).toMatch(/IV/);
    expect(first("B♭").closest("#sk-first-out")).not.toBeNull();
    first("F").click();
    vi.runAllTimers();
    expect(heard.struck.length).toBe(1);
    expect(line()).toBe("C major: ");   // heard, not put in yet
    $("#sk-begin-go").click();
    expect(line()).toBe("C major: F");
    expect(shown()).toEqual(["try", "inside", "ear"]);
    expect($('#sk-wants [aria-pressed="true"]').dataset.want).toBe("songs");
    expect($("#sk-tries").textContent).not.toMatch(/already goes/);
    expect(all("#sk-strip .arr").length).toBe(0);
    $("#sk-tries [data-keep]").click();
    expect(line()).toMatch(/^C major: F \S+$/);
    expect(shown().length).toBe(8);
  });

  it("begins from the map, from a name typed, and from an example loop", () => {
    open();
    $("#sk-clear").click();
    const tri = () => $('#sk-svg .tr[data-root="9"][data-min="1"]');
    const at = tri().dataset.t, tap = () => $(`#sk-svg .tr[data-t="${at}"]`).dispatchEvent(new MouseEvent("click", { bubbles: true }));
    tap();
    expect($("#sk-picked").textContent).toMatch(/Am \(vi\)/);
    expect(line()).toBe("C major: ");
    tap();
    expect(line()).toBe("C major: Am");
    $("#sk-undo").click();
    $("#sk-typed").value = "Dm7 G7";
    $("#sk-typed-add").click();
    expect(line()).toBe("C major: Dm7 G7");
    $("#sk-clear").click();
    const away = all("#sk-examples li").find((li) => /never plays C \(I\)/.test(li.textContent));
    away.querySelector("[data-keep]").click();
    expect(line()).toBe("C major: Em7 A7 Dm7 G7");
    expect($("#sk-start").hidden).toBe(true);
    $("#sk-clear").click();
    const passing = all("#sk-examples li").find((li) => /diminished/.test(li.textContent));
    expect(passing.querySelector(".chips").textContent).toBe("CIC♯°7♯i°7Dm7ii7G7V7");
    passing.querySelector("[data-keep]").click();
    expect(line()).toBe("C major: C C♯°7 Dm7 G7");
  });

  it("removes down to the last chord, a loop playing stopped with it", () => {
    const heard = open();
    type("C F");
    $("#sk-loop").click();
    vi.advanceTimersByTime(100);
    $('#sk-tools [data-do="remove"]').click();
    $('#sk-tools [data-do="remove"]').click();
    expect(line()).toBe("C major: ");
    vi.advanceTimersByTime(20000);
    const n = heard.struck.length;
    vi.advanceTimersByTime(20000);
    expect(heard.struck.length).toBe(n);
    expect($("#sk-loop").getAttribute("aria-pressed")).toBe("false");
  });

  it("plays an example whole, and the MIDI keyboard's first chord goes in first", () => {
    const heard = open();
    $("#sk-clear").click();
    $("#sk-examples [data-hear]").click();
    vi.runAllTimers();
    expect(heard.struck.length).toBe(3);   // C B♭ F
    $("#sk-rec").click();
    document.dispatchEvent(new CustomEvent("guide-keyboard", { detail: { notes: [53, 57, 60] } }));
    vi.runAllTimers();
    expect(line()).toBe("C major: F");
  });
});

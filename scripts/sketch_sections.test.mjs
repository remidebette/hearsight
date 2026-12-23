// @vitest-environment happy-dom
// The sketchpad page (docs/sketch.html) in happy-dom: opened by scripts/guide_page.mjs, driven by its controls. What it
// keeps: a loop opened by a link (?loop=...) beside the sections already kept, never in place of them, in memory only
// until it is edited, and not opened twice by a reload; Undo within a section only; a section removed brought back.
// What the music logic gives (sketchMusic) is checked against the Python by scripts/sketch_page_test.py.
import { readFileSync } from "node:fs";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import * as Theory from "../hearsight/webui/theory.js";
import { openPage } from "./guide_page.mjs";

const SECTIONS = "transcriptor.sketchSections";
// The page opened at `search` ("?loop=..."), on what the storage holds
const open = (search = "") => openPage("sketch.html", { search, scripts: ["next_counts.js", "sketch_music.js"] });
const link = (line) => "?loop=" + encodeURIComponent(line);
const $ = (sel) => document.querySelector(sel);
const all = (sel) => [...document.querySelectorAll(sel)];
const line = () => $("#sk-export").value;
const names = () => all("#sk-secs [data-sec]").map((b) => b.textContent);
const chosen = () => all("#sk-secs [data-sec]").findIndex((b) => b.getAttribute("aria-pressed") === "true");
const section = (i) => $(`#sk-secs [data-sec="${i}"]`).click();
const type = (text) => { $("#sk-typed").value = text; $("#sk-typed-use").click(); };
const undo = () => $("#sk-undo").click();
const kept = () => JSON.parse(localStorage.getItem(SECTIONS));
const roots = (sec) => sec.sketch.chords.map((c) => c[0]);
// Two sections of the user's own: A, C F G C; B, Am Dm Em Am
function twoSections() {
  open();
  type("C F G C");
  $("#sk-sec-add").click();
  type("Am Dm Em Am");
}

describe("the sketchpad keeps what was written (sketch.html)", () => {
  beforeEach(() => { localStorage.clear(); });

  it("opens a linked loop beside the kept sections, and writes nothing until it is edited", () => {
    twoSections();
    const before = kept();
    open(link("G major: G D Em C"));
    expect(names()).toEqual(["A", "B", "C"]);
    expect(chosen()).toBe(2);
    expect(line()).toBe("G major: G D Em C");
    expect($("#sk-sec-note").textContent).toMatch(/C/);
    expect(kept()).toEqual(before);
    type("G D C D");
    expect(kept().map((s) => s.name)).toEqual(["A", "B", "C"]);
    expect(kept().map(roots)).toEqual([[0, 5, 7, 0], [9, 2, 4, 9], [7, 2, 0, 2]]);
    section(0);
    expect(line()).toBe("C major: C F G C");
  });

  it("keeps no linked loop that was not edited, whatever else is", () => {
    twoSections();
    open(link("G major: G D Em C"));
    section(0);
    type("C Dm G C");
    expect(kept().map(roots)).toEqual([[0, 2, 7, 0], [9, 2, 4, 9]]);
    open();
    expect(names()).toEqual(["A", "B"]);
    expect(chosen()).toBe(0);
  });

  it("does not open an edited link again on a reload", () => {
    twoSections();
    open(link("G major: G D Em C"));
    type("G D C D");
    expect(window.location.search).toBe("");
    open(window.location.search);
    expect(names()).toEqual(["A", "B", "C"]);
    expect(chosen()).toBe(2);
    expect(line()).toBe("G major: G D C D");
  });

  it("goes to the kept section that already holds the linked loop", () => {
    twoSections();
    open(link("C major: C F G C"));
    expect(names()).toEqual(["A", "B"]);
    expect(chosen()).toBe(0);
  });

  it("opens a linked loop after four kept sections without touching any", () => {
    twoSections();
    $("#sk-sec-add").click();
    type("C Dm");
    $("#sk-sec-add").click();
    type("C Em");
    const before = kept();
    expect(before.length).toBe(4);
    open(link("G major: G D Em C"));
    type("G D C D");
    expect(kept().slice(0, 4)).toEqual(before);
    expect(roots(kept()[4])).toEqual([7, 2, 0, 2]);
  });

  it("opens a linked loop alone where nothing is kept, and beside a draft kept before the sections", () => {
    open(link("G major: G D Em C"));
    expect(names()).toEqual(["A"]);
    expect(kept()).toBeNull();
    localStorage.setItem("transcriptor.sketchDraft", JSON.stringify({ tonic: 0, minor: false, tempo: 90, chords: [[0, "", null, 1], [5, "", null, 1]] }));
    open(link("G major: G D Em C"));
    expect(names()).toEqual(["A", "B"]);
    section(0);
    expect(line()).toBe("C major: C F");
  });

  it("opens the loop lifted a step as a new section, in its own key, the new V before it", () => {
    open(link("G major: G D Em C"));
    const lift = all("#os-list li").find((x) => /a whole step higher, the same degrees/.test(x.textContent));
    expect(lift.textContent).toMatch(/through E: VI here, V there/);
    lift.querySelector("[data-open]").click();
    expect(names()).toEqual(["A", "B"]);
    expect(line()).toBe("A major: E A E F♯m D");
    section(0);
    expect(line()).toBe("G major: G D Em C");
  });

  it("opens the loop a whole step higher with no V before it", () => {
    open(link("C major: C Am F G"));
    const lift = all("#os-list li").find((x) => /straight there from G: V here, IV there/.test(x.textContent));
    lift.querySelector("[data-open]").click();
    expect(names()).toEqual(["A", "B"]);
    expect(line()).toBe("D major: D Bm G A");
  });

  it("opens the loop a fourth higher with the loop again after it, so that it comes home", () => {
    open(link("C major: C Am F G"));
    const away = all("#os-list li").find((x) => /a fourth higher, then home again/.test(x.textContent));
    expect(away.textContent).toMatch(/through C: I here, V there · back by F: I there, IV here/);
    away.querySelector("[data-open]").click();
    expect(names()).toEqual(["A", "B", "C"]);
    expect(line()).toBe("F major: C F Dm B♭ C F");
    expect($("#os-status").textContent).toMatch(/section B, then your loop again as section C/);
    section(2);
    expect(line()).toBe("C major: C Am F G");
  });

  it("says how each section leads to the next, once there are two", () => {
    open(link("C major: C Am F G"));
    expect($("#os-joins").textContent).toBe("");
    all("#os-list li").find((x) => /straight there from G/.test(x.textContent)).querySelector("[data-open]").click();
    const rows = () => all("#os-joins li").map((x) => x.textContent);
    expect(rows()).toHaveLength(1);
    expect(rows()[0]).toMatch(/A → B C major, then D major: 5 of the seven notes stay · the same degrees: I vi IV V · chords in both: G \(V, then IV\)/);
    expect(rows()[0]).toMatch(/at the join: G \(V, then IV\), D \(I\)/);
    section(0);
    all("#os-list li").find((x) => /flat-side chorus/.test(x.textContent)).querySelector("[data-open]").click();
    expect(rows()).toHaveLength(2);
  });

  it("colours the loop one chord at a time, the list starting again once one is kept", () => {
    open(link("G major: G Em Am D"));
    const rows = () => all("#sk-colours li .txt").map((x) => x.textContent);
    expect(rows()).toHaveLength(5);
    expect(rows()[1]).toMatch(/C Cm IV iv · on the way back to G \(I\) · E \(6\) falls a half step to E♭ \(♭6\), then to D \(5\)/);
    expect(rows()[2]).toMatch(/B7 III7 · before Em \(vi\) · D♯ \(♯5\), outside the key, climbs a half step to E \(6\)/);
    $('#sk-colours [data-keep="1"]').click();
    expect(line()).toBe("G major: G B7 Em Am D");
    expect(rows().some((x) => /^B7/.test(x))).toBe(false);
    undo();
    expect(line()).toBe("G major: G Em Am D");
    expect($("#sk-colour-start")).toBe(null);          // it is the loop to start from
    type("G C");
    for (let i = 0; i < 9 && $("#sk-colours [data-keep]"); i++) $("#sk-colours [data-keep]").click();
    expect($("#sk-colours .none").textContent).toBe("No colour left to add here.");
    expect($("#sk-colour-start").textContent).toBe("Or start from G Em Am D (I vi ii V), as a new section");
    $("#sk-colour-start").click();
    expect(line()).toBe("G major: G Em Am D");
    expect(names()).toEqual(["A", "B"]);
  });

  it("plays the loop as it is, then with the colour asked for", () => {
    vi.useFakeTimers();
    try {
      const heard = open(link("G major: C G"));
      const played = (i) => { heard.shown.length = 0; $(`#sk-colours [data-hear="${i}"]`).click(); vi.advanceTimersByTime(20000); return [...heard.shown]; };
      expect(played(0)).toEqual(["C", "G"]);
      expect(played(1)).toEqual(["C", "Cm", "G"]);
    } finally { vi.useRealTimers(); }
  });

  it("reads the join from the section as it is after an edit", () => {
    twoSections();
    const row = () => $("#os-joins li").textContent;
    expect(row()).toMatch(/at the join: C \(I\), Am \(vi\)/);
    type("Dm G");
    expect(row()).toMatch(/at the join: C \(I\), Dm \(ii\)/);
    section(0);
    type("C G");
    expect(row()).toMatch(/at the join: G \(V\), Dm \(ii\)/);
  });

  it("opens a blues form or another loop as a new section, the one it came from kept", () => {
    open(link("G major: G D Em C"));
    $('#os-forms [data-form="0"]').click();
    expect(names()).toEqual(["A", "B"]);
    expect(kept().map((s) => s.sketch.chords.length)).toEqual([4, 12]);
    expect(kept()[0].sketch.tonic).toBe(7);
    section(0);
    $("#os-list [data-open]:last-of-type").click();
    expect(names()).toEqual(["A", "B", "C"]);
    section(0);
    expect(line()).toBe("G major: G D Em C");
  });

  it("keeps a change picked under an intention, and Undo takes it back", () => {
    open();
    const before = line();
    for (const id of all("#sk-wants [data-want]").map((b) => b.dataset.want)) {
      $(`#sk-wants [data-want="${id}"]`).click();
      $("#sk-tries [data-keep]").click();
      expect(line(), id).not.toBe(before);
      undo();
      expect(line(), id).toBe(before);
    }
  });

  it("says where songs go next in the style chosen, and keeps the style for the next visit", () => {
    const labels = () => all("#sk-tries li .txt b").map((b) => b.textContent);
    const style = (s) => $(`#sk-tries [data-style="${s}"]`).click();
    open();
    type("C Am");
    all("#sk-strip .slot")[1].click();
    $('#sk-wants [data-want="songs"]').click();
    expect(labels()[0]).toBe("F");
    type("C Am F G");   // the loop goes to F already: said, not offered again
    all("#sk-strip .slot")[1].click();
    style("rock");
    expect($("#sk-tries").textContent).toMatch(/already goes where one of them goes: F \(IV\)\./);
    expect(labels()).not.toContain("F");
    all("#sk-strip .slot")[3].click();   // after the last chord the loop goes to its first
    expect($("#sk-tries").textContent).toMatch(/already goes where one of them goes: C \(I\)\./);
    expect(labels()).not.toContain("C");
    type("C5 Bb5");
    all("#sk-strip .slot")[1].click();
    style("rock");
    expect(labels()).toEqual(["F5", "G5"]);   // C5 is where the loop goes
    expect($("#sk-tries li").textContent).toMatch(/\d+ of \d+ rock songs, after C5 B♭5/);
    expect($("#sk-tries li").textContent).toMatch(/double plagal: I ♭VII IV/);
    type("C Csus4");   // nothing is counted after a sus chord
    all("#sk-strip .slot")[1].click();
    style("soul");
    expect($("#sk-tries").textContent).not.toMatch(/soul and funk songs/);
    type("Am D");
    all("#sk-strip .slot")[1].click();
    expect($("#sk-tries li").textContent).toMatch(/\d+ of \d+ soul and funk songs, after Am D/);
    style("rock");
    open();
    $('#sk-wants [data-want="songs"]').click();
    expect($('#sk-tries [data-style="rock"]').getAttribute("aria-pressed")).toBe("true");
  });

  it("reads What waits round a chord it cannot read", () => {
    open(link("C major: C F Gsus4 G"));
    expect($("#wt-verdict").textContent).toMatch(/Gsus4/);
    expect(all("#wt-ring .nd").length).toBe(4);
    expect(all("#wt-ring .nd.unread").length).toBe(1);
    expect(all("#wt-piles button").length).toBe(3);
  });

  it("undoes the edits of the section shown, never another's", () => {
    twoSections();
    undo();
    expect(line()).toBe("C major: C F G C");   // B as it was copied from A
    expect($("#sk-undo").disabled).toBe(true);
    undo();
    expect(line()).toBe("C major: C F G C");
    type("Am Dm Em Am");
    section(0);
    undo();
    expect(line()).toBe("C major: C Am F G");  // A's own edit undone
    section(1);
    expect(line()).toBe("C major: Am Dm Em Am");
    undo();
    expect(line()).toBe("C major: C F G C");
  });

  it("brings back a section removed, with its own Undo", () => {
    twoSections();
    section(0);
    $("#sk-sec-del").click();
    expect(names()).toEqual(["B"]);
    expect(kept().length).toBe(1);
    expect(line()).toBe("C major: Am Dm Em Am");
    undo();
    expect(names()).toEqual(["A", "B"]);
    expect(chosen()).toBe(0);
    expect(line()).toBe("C major: C F G C");
    expect(kept().map(roots)).toEqual([[0, 5, 7, 0], [9, 2, 4, 9]]);
    undo();
    expect(line()).toBe("C major: C Am F G");
  });

  it("keeps a section's letter a letter with Do Ré Mi (A is no La)", () => {
    const letters = (el) => !!el.closest("[data-letters]");
    twoSections();
    expect(all("#sk-secs button").every(letters)).toBe(true);
    expect([letters($("#sk-sec-note")), letters($("#os-status"))]).toEqual([true, true]);
    expect(letters($("#sk-undo"))).toBe(false);   // "Undo: Am added" names a chord
    $("#sk-sec-del").click();
    expect($("#sk-undo").title).toMatch(/section B/);
    expect(letters($("#sk-undo"))).toBe(true);
  });

  it("has a word of the page for each word the theory gives it, so that all of them are translated", () => {
    const page = readFileSync("docs/sketch.html", "utf-8");
    const words = /const WORDS = \{([\s\S]*?)\n?\s*\};/.exec(page)[1];
    const rules = readFileSync("hearsight/waiting.py", "utf-8").matchAll(/return "([^"]*[a-z]{3,}[^"]*)"/g);
    for (const m of Theory.MODES) expect(words, m.name).toContain(`${m.name}: GuideSite.t("${m.name}")`);
    const theirs = [...Theory.TABLES.moves, ...[...rules].map((m) => m[1]).filter((w) => !["maj", "min", "dim", "aug", "vii°/X"].includes(w))];
    expect(theirs.length).toBeGreaterThan(15);
    for (const w of theirs.filter(Boolean)) expect(words, w).toContain(`"${w}": GuideSite.t(`);
  });

  it("says each suggestion, position and wait in the page's language", () => {
    open(link("C major: Dm7 G7 Cmaj7 Fm"));
    const site = globalThis.GuideSite, plain = site.t;
    try {
      site.t = (s, vars) => "«" + plain(s, vars) + "»";   // a language that marks what goes through t
      open(link("C major: Dm7 G7 Cmaj7 Fm"));
      const outside = (el) => { let s = el.textContent, was; do { was = s; s = s.replace(/«[^«»]*»/g, ""); } while (s !== was); return s; };
      let rows = 0;
      for (const want of all("#sk-wants button").map((b, i) => i)) {
        all("#sk-wants button")[want].click();
        for (const b of all("#sk-tries li .txt b, #sk-tries li details.src")) b.remove();   // the chords, and the sources cited
        for (const row of all("#sk-tries li .txt")) { rows++; expect(outside(row).replace(/[♭♯]?[iIvV]+[°ø]?(maj)?\d*/g, ""), row.textContent).not.toMatch(/[a-z]{3,}/i); }
      }
      expect(rows).toBeGreaterThan(8);
      expect($("#sk-reads").textContent).toMatch(/«home»/);
    } finally { site.t = plain; }
  });
});

describe("the sketchpad's map sounds what it shows (sketch.html)", () => {
  beforeEach(() => { localStorage.clear(); vi.useFakeTimers(); });
  afterEach(() => { vi.useRealTimers(); });
  // The pitches of a triangle's corners, read from its drawing: a side right is a fifth (7), a row up half a side right a
  // major third (4), from the home note at (0, 0)
  const drawnAt = (el, home) => el.getAttribute("points").split(" ").map((p) => p.split(",").map(Number))
    .map(([x, y]) => { const row = Math.round(-y / (26 * Math.sqrt(3))); return home + 7 * Math.round(x / 52 - row / 2) + 4 * row; }).sort((a, b) => a - b);
  const loop = (heard) => { heard.struck.length = 0; $("#sk-once").click(); vi.runAllTimers(); return heard.struck.map((m) => [...m]); };

  it("plays the loop, a tile and the MIDI's notes at the pitches of the triangles lit", () => {
    const heard = open(link("C major: C Am F G"));
    const at = [0, 1, 2, 3].map((i) => drawnAt($(`#sk-svg .tr[data-step="${i}"]`), 60)), want = at.map((n) => [n[0] - 12, ...n]);
    expect(want[3]).toEqual([43, 55, 59, 62]);   // G under C
    expect(loop(heard)).toEqual(want);
    heard.struck.length = 0;
    $('#sk-strip .slot[data-i="3"]').click();
    vi.runAllTimers();
    expect(heard.struck).toEqual([want[3]]);
  });

  it("plays the B♭ of C B♭ F just under the C, not an octave lower", () => {
    const heard = open(link("C major: C B♭ F"));
    expect(loop(heard)).toEqual([[48, 60, 64, 67], [46, 58, 62, 65], [41, 53, 57, 60]]);
  });

  it("plays every copy of a chord at its own pitch, right or up always higher", () => {
    const heard = open(link("C major: C Am F G"));
    for (const i of all("#sk-svg .tr").map((el) => el.dataset.t)) {
      const el = $(`#sk-svg .tr[data-t="${i}"]`), want = drawnAt(el, 60);
      heard.struck.length = 0;
      el.dispatchEvent(new MouseEvent("click", { bubbles: true }));
      vi.runAllTimers();
      expect([...heard.struck[0]].sort((a, b) => a - b), i).toEqual(want);
    }
  });

  it("leaves the map for the closest voices only when Voice-led is asked for", () => {
    const heard = open(link("C major: C F C F")), drawn = loop(heard);
    expect($("#sk-vl").checked).toBe(false);
    $("#sk-vl").checked = true;
    $("#sk-vl").dispatchEvent(new Event("change"));
    expect(loop(heard)).not.toEqual(drawn);
  });
});

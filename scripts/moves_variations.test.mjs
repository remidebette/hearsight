// @vitest-environment happy-dom
// The chord moves guide's section "Making another progression from one" (docs/moves.html, #variations) in happy-dom:
// the page's own scripts run on its own markup, with stand-ins for the shared sound (GuideSound) and the on-screen
// Exquis (GuideExquis), and the section driven by its controls: the start chosen, a chord chosen on the strip (sounded,
// shown on the on-screen Exquis, outlined with aria-pressed, its steps listed under it), a step taken by its row (the
// strip redrawn with the chords it changed marked, the chord chosen after it), Undo on the last step's line (the chart
// and the chord chosen before it), Start again, the key changed (the steps and the chord chosen kept, renamed), the
// level changed (the start again), the steps in front of a chord in their order with the two forms of the ii, a start
// typed by name (in the key shown, a loop, a minor key, the separators, a name not read), Play and Stop; the applied
// chords' marks under the tiles and the line of the chords left under the strip, after steps, Undo, Start again, a typed
// start, a key and a level change, on a loop and in a minor key. What the steps, their words and the marks are is
// checked against the Python by scripts/guide_page_test.py ("variations"); this checks that the section shows them and
// that its buttons do what they say.
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import * as Theory from "../hearsight/webui/theory.js";
import * as Util from "../hearsight/webui/util.js";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const page = readFileSync(join(ROOT, "docs", "moves.html"), "utf-8");
const body = page.slice(page.indexOf("<body"), page.indexOf("</body>"));
const block = /<script type="application\/json" id="moves-table">[\s\S]*?<\/script>/.exec(page)[0];
const scripts = [/<script id="moves-music">([\s\S]*?)<\/script>/, /<script>\s*(\/\/ -+ page[\s\S]*?)<\/script>/]
  .map((re) => re.exec(page)[1]);
const SITE = new Function(readFileSync(join(ROOT, "docs", "guide_site.js"), "utf-8") + "\nreturn GuideSite;")();
const markup = body.slice(body.indexOf(">") + 1).replace(/<script[\s\S]*?<\/script>/g, "") + block;

const runScripts = new Function(scripts.join("\n"));

let log, stopRun;
function load() {
  stopRun?.();
  stopRun = null;
  log = [];
  document.body.innerHTML = markup;
  globalThis.Theory = Theory;
  globalThis.Util = Util;
  globalThis.GuideSound = { ready: async () => null, strike: (notes) => log.push(["strike", notes]), stop: () => log.push(["stop"]),
    controls: (_el, opts) => { stopRun = opts && opts.onChange; } };
  globalThis.GuideExquis = { show: (chord) => log.push(["show", chord && chord.name]), onDeviceKey: () => {} };
  globalThis.GuideTheory = { run: (f) => f() };
  globalThis.GuideSite = SITE;
  runScripts();
}
const $ = (sel) => document.querySelector(sel);
const all = (sel) => [...document.querySelectorAll(sel)];
const tiles = () => all("#var-now .sc");
const strip = () => all("#var-now .sc b").map((b) => b.textContent);
const chosen = () => tiles().map((t) => t.getAttribute("aria-pressed") === "true").indexOf(true);
const heading = () => $("#var-actions > h3").textContent;
const rows = () => all("#var-actions .var-act").map((b) => b.textContent.replace(/\s+/g, " ").trim());
const headings = () => all("#var-actions h4").map((h) => h.textContent);
const steps = () => all("#var-steps li > span").map((s) => s.textContent);
const pick = (i) => tiles()[i].click();
const take = (text) => {
  const b = all("#var-actions .var-act").find((x) => x.textContent.replace(/\s+/g, " ").trim() === text);
  expect(b, text).toBeTruthy();
  b.click();
};
const choose = (sel, value) => { const s = $(sel); s.value = String(value); s.dispatchEvent(new Event("change")); };
const settle = () => new Promise((r) => setTimeout(r, 0));

const stopPlayers = () => {
  stopRun?.();
  stopRun = null;
};

describe("making another progression from one (moves.html #variations)", () => {
  beforeEach(() => { load(); });
  afterEach(() => { stopPlayers(); });

  it("lists the starts, chooses the last chord and lists its steps under their headings", () => {
    expect(all("#var-start option").map((o) => o.textContent)).toEqual([
      "Home, then IV", "I vi IV V, as a loop", "ii V I", "I V vi IV, as a loop", "i iv V in a minor key, as a loop",
      "the chords typed"]);
    expect(strip()).toEqual(["C", "F"]);
    expect(chosen()).toBe(1);
    expect(heading()).toMatch(/^F IV, chord 2 of 2/);
    expect(headings()).toEqual(["Add in front of it", "Put in its place"]);
    expect(rows()).toContain("C7 applied V7");
    expect(all("#jump a").map((a) => a.getAttribute("href"))).toContain("#variations");
    expect($("#var-steps").textContent).toMatch(/None yet/);
    expect($("#var-undo")).toBeNull();
    expect($("#var-again").disabled).toBe(true);
    // no Hear: the tiles and Play are how one listens
    expect(all("#variations button").some((b) => /Hear/.test(b.textContent))).toBe(false);
    // each row's rule says what it does and where it comes from
    for (const s of all("#var-actions .src")) expect(s.textContent).toMatch(/Open Music Theory|Rohrmeier|Tagg/);
  });

  it("lists only the chosen chord's steps, chosen by a tile", () => {
    pick(0);
    expect(chosen()).toBe(0);
    expect(tiles()[1].getAttribute("aria-pressed")).toBe("false");
    expect(heading()).toMatch(/^C I, chord 1 of 2/);
    expect(rows()).not.toContain("C7 applied V7");   // F's applied V7 is listed under F only
    pick(1);
    expect(rows()).toContain("C7 applied V7");
  });

  it("takes steps, keeps the chord acted on chosen, and undoes them one by one", () => {
    $('.seg button[data-level="sev"]').click();
    expect(strip()).toEqual(["Cmaj7", "Fmaj7"]);
    take("Gm7 C7 ii-V");
    expect(strip()).toEqual(["Cmaj7", "Gm7", "C7", "Fmaj7"]);
    expect(chosen()).toBe(3);   // Fmaj7, at its new place
    // the button pressed is gone: the focus is on the chosen chord's tile, not lost to the page
    expect(document.activeElement).toBe(tiles()[3]);
    expect(tiles().map((b) => b.classList.contains("changed"))).toEqual([false, true, true, false]);
    pick(1);
    take("Am7♭5 D7 ii-V");
    expect(chosen()).toBe(3);   // Gm7
    pick(2);
    take("A♭7 tritone substitution");
    expect(chosen()).toBe(2);   // the new chord
    pick(4);
    take("F♯7 tritone substitution");
    expect(strip()).toEqual(["Cmaj7", "Am7♭5", "A♭7", "Gm7", "F♯7", "Fmaj7"]);
    expect(all("#var-now .sc.changed b").map((b) => b.textContent)).toEqual(["F♯7"]);
    expect(steps()).toHaveLength(4);
    expect(steps()[3]).toBe("C7 replaced by F♯7: its tritone substitute");
    // Undo sits on the last step's line only
    expect(all("#var-steps li").map((li) => !!li.querySelector("#var-undo"))).toEqual([false, false, false, true]);
    // the key changed: the same chart and chord chosen, named in the new key
    pick(0);
    $("#key").focus();
    choose("#key", 2);
    expect(document.activeElement).toBe($("#key"));   // a key change leaves the focus where it is
    expect(strip()).toEqual(["Dmaj7", "Bm7♭5", "B♭7", "Am7", "G♯7", "Gmaj7"]);
    expect(chosen()).toBe(0);
    expect(steps()[0]).toBe("Am7 D7 added before Gmaj7: the ii-V of Gmaj7");
    $("#var-undo").click();
    expect(strip()).toEqual(["Dmaj7", "Bm7♭5", "B♭7", "Am7", "D7", "Gmaj7"]);
    expect(chosen()).toBe(4);   // D7, chosen before that step
    expect(document.activeElement).toBe(tiles()[4]);   // Undo is gone from that line: the focus on the chosen tile
    $("#var-undo").click();
    expect(chosen()).toBe(2);
    $("#var-undo").click();
    expect(strip()).toEqual(["Dmaj7", "Am7", "D7", "Gmaj7"]);
    expect(chosen()).toBe(1);
    $("#var-undo").click();
    expect(strip()).toEqual(["Dmaj7", "Gmaj7"]);
    expect(chosen()).toBe(1);
    expect($("#var-undo")).toBeNull();
    take("Am7 D7 ii-V");
    $("#var-again").click();
    expect(strip()).toEqual(["Dmaj7", "Gmaj7"]);
    expect(steps()).toEqual([]);
    expect($("#var-again").disabled).toBe(true);
    expect(document.activeElement).toBe(tiles()[chosen()]);   // Start again is disabled: the focus on the chosen tile
    // the level changed: the start again, at that level
    take("Am7 D7 ii-V");
    $('.seg button[data-level="tri"]').click();
    expect(strip()).toEqual(["D", "G"]);
    expect(steps()).toEqual([]);
    expect(chosen()).toBe(1);
  });

  it("starts a loop on a chord, and reads a minor start from its minor home", () => {
    choose("#var-start", 1);
    expect(strip()).toEqual(["C", "Am", "F", "G"]);
    pick(0);
    expect(headings()).not.toContain("Start the loop on it");   // not on its first chord
    pick(2);
    expect(headings()).toContain("Start the loop on it");
    take("F G C Am rotation");
    expect(strip()).toEqual(["F", "G", "C", "Am"]);
    expect(chosen()).toBe(0);
    expect(all("#var-now .sc.changed")).toHaveLength(0);
    expect($("#var-now .lead").textContent).toMatch(/^C major, played as a loop/);
    choose("#var-start", 4);
    expect(strip()).toEqual(["Am", "Dm", "E"]);
    expect(all("#var-now .sc small:not(.new):not(.ap)").map((s) => s.textContent)).toEqual(["i", "iv", "V"]);
    expect($("#var-now .lead").textContent).toMatch(/^A minor/);
    for (const i of [0, 1, 2]) { pick(i); expect(rows().some((w) => /mode mixture/.test(w))).toBe(false); }
  });

  it("lists the steps in front of a chord, commonest first, the ii in both forms; chains from ii V I", () => {
    $('.seg button[data-level="sev"]').click();
    choose("#var-start", 2);
    expect(strip()).toEqual(["Dm7", "G7", "Cmaj7"]);
    pick(0);
    expect(rows()).toEqual([
      "A7 applied V7", "Em7♭5 A7 ii-V", "Em7 A7 ii-V, its ii as in a major key", "Am7 the diatonic fifth",
      "Gm7 its IV (plagal)", "C♯dim7 leading-tone diminished chord",
      "D7 applied chord as a substitution", "Dm7♭5 mode mixture"]);
    pick(1);
    expect(rows().slice(0, 8)).toEqual([
      "D7 applied V7", "Am7 D7 ii-V", "Am7♭5 D7 ii-V, its ii as in a minor key", "Cmaj7 its IV (plagal)",
      "F♯dim7 leading-tone diminished chord", "Fmaj7 IV before V", "A♭maj7 ♭VI before V",
      "Gdim7 common-tone diminished seventh"]);
    for (const s of all("#var-actions .src")) expect(s.textContent).toMatch(/Open Music Theory|Rohrmeier|Tagg/);
    // A7 before Dm7, then Em7 before A7
    pick(0);
    take("A7 applied V7");
    pick(0);
    take("Em7 applied ii, its ii as in a major key");
    expect(strip()).toEqual(["Em7", "A7", "Dm7", "G7", "Cmaj7"]);
    expect(steps()[1]).toBe("Em7 added before A7: the applied ii of A7, its ii as in a major key");
    // the ii-V Em7 A7 before Dm7 in one step
    $("#var-again").click();
    pick(0);
    take("Em7 A7 ii-V, its ii as in a major key");
    expect(strip()).toEqual(["Em7", "A7", "Dm7", "G7", "Cmaj7"]);
    expect(steps()).toEqual(["Em7 A7 added before Dm7: the ii-V of Dm7, its ii as in a major key"]);
    // Am7 before Dm7 by the diatonic fifth, then Em7 before Am7
    $("#var-again").click();
    pick(0);
    take("Am7 the diatonic fifth");
    pick(0);
    take("Em7 the diatonic fifth");
    expect(strip()).toEqual(["Em7", "Am7", "Dm7", "G7", "Cmaj7"]);
  });

  const type = (text, { loop = false, minor = false, enter = false } = {}) => {
    $("#var-typed").value = text;
    $("#var-typed-loop").checked = loop;
    $("#var-typed-minor").checked = minor;
    if (enter) $("#var-typed").dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));
    else $("#var-typed-go").click();
  };
  const numerals = () => all("#var-now .sc small:not(.new):not(.ap)").map((s) => s.textContent);
  const status = () => $("#var-typed-status").textContent;

  it("starts from chords typed by name, in the key shown", () => {
    expect($("#var-typed").getAttribute("placeholder")).toBe("Cmaj7 Fmaj7");
    expect($("#var-typed-hint").textContent).toMatch(/key menu first/);
    expect($("#var-typed-status").getAttribute("role")).toBe("status");
    // "CMaj7 => FMaj7" in C: the start "Home, then IV" at the sevenths, the same steps
    $('.seg button[data-level="sev"]').click();
    pick(1);
    const homeIv = rows();
    type("CMaj7 => FMaj7");
    expect(strip()).toEqual(["Cmaj7", "Fmaj7"]);
    expect(numerals()).toEqual(["Imaj7", "IVmaj7"]);
    expect(chosen()).toBe(1);
    expect(rows()).toEqual(homeIv);
    expect(status()).toBe("");
    // the separators, by Enter
    for (const text of ["Cmaj7, Fmaj7", "Cmaj7 | Fmaj7", "Cmaj7 → Fmaj7", "Cmaj7->Fmaj7", "Cmaj7  Fmaj7"]) {
      type("G7", { enter: true });
      expect(strip()).toEqual(["G7"]);
      type(text, { enter: true });
      expect(strip(), text).toEqual(["Cmaj7", "Fmaj7"]);
    }
    // a step, Start again back to the typed chords; a key change moves them
    take("Gm7 C7 ii-V");
    expect(strip()).toEqual(["Cmaj7", "Gm7", "C7", "Fmaj7"]);
    choose("#key", 2);
    expect(strip()).toEqual(["Dmaj7", "Am7", "D7", "Gmaj7"]);
    $("#var-again").click();
    expect(strip()).toEqual(["Dmaj7", "Gmaj7"]);
    expect(steps()).toEqual([]);
    // the level changed: the typed chords again, as typed, no step kept
    take("Am7 D7 ii-V");
    $('.seg button[data-level="tri"]').click();
    expect(strip()).toEqual(["Dmaj7", "Gmaj7"]);
    expect(steps()).toEqual([]);
    // another start chosen from the menu leaves the typed chords
    choose("#var-start", 2);
    expect(strip()).toEqual(["Em", "A", "D"]);
  });

  it("a typed start in another key, a loop, a minor key; a name not read starts nothing", () => {
    choose("#key", 2);   // D major: the names keep their notes, the numerals are D's
    type("Cmaj7 Fmaj7");
    expect(strip()).toEqual(["Cmaj7", "Fmaj7"]);
    expect(numerals()).toEqual(["♭VIImaj7", "♭IIImaj7"]);
    pick(1);
    take("C7 applied V7");
    expect(strip()).toEqual(["Cmaj7", "C7", "Fmaj7"]);
    // a loop
    choose("#key", 0);
    type("Am F C G", { loop: true });
    expect($("#var-now .lead").textContent).toMatch(/^C major, played as a loop/);
    pick(2);
    expect(headings()).toContain("Start the loop on it");
    // a minor key: the relative minor of the key shown, its numerals from i
    type("Am Dm E7", { loop: true, minor: true });
    expect($("#var-now .lead").textContent).toMatch(/^A minor/);
    expect(numerals()).toEqual(["i", "iv", "V7"]);
    // names not read: said, and the progression kept
    type("Am Xyz H7 N.C.");
    expect(status()).toBe("Not read: Xyz, H7, N.C.");
    expect(strip()).toEqual(["Am", "Dm", "E7"]);
    // an empty field does nothing
    type("   ");
    expect(status()).toBe("");
    expect(strip()).toEqual(["Am", "Dm", "E7"]);
  });

  const marks = () => tiles().map((t) => t.querySelector("small.ap")?.textContent ?? null);
  const leftLine = () => $("#var-now .left-line");
  const left = () => (leftLine().hidden ? null : leftLine().textContent);

  it("marks the applied chords under the tiles and names the chords left, after every step", () => {
    // Home, then IV: no chord is applied, the line is hidden
    expect(marks()).toEqual([null, null]);
    expect(left()).toBeNull();
    expect(leftLine().textContent).toBe("");
    $('.seg button[data-level="sev"]').click();
    take("Gm7 C7 ii-V");
    expect(strip()).toEqual(["Cmaj7", "Gm7", "C7", "Fmaj7"]);
    expect(marks()).toEqual([null, "ii of C7", "V of Fmaj7", null]);
    expect(left()).toBe("Left without the applied chords: Cmaj7 Fmaj7");
    // the applied mark and the last step's "added" both under a changed tile, both said by its label
    expect(all("#var-now .sc")[1].querySelector("small.new").textContent).toBe("added");
    expect(tiles()[1].getAttribute("aria-label")).toMatch(/; the ii of C7; added by the last step$/);
    expect(tiles()[2].querySelector("small.ap").getAttribute("title")).toBe("the applied dominant of Fmaj7");
    expect(tiles()[0].getAttribute("aria-label")).not.toMatch(/applied|the ii/);
    // a replacement: the tritone substitute, its ii a half step above it
    pick(2);
    take("F♯7 tritone substitution");
    expect(marks()).toEqual([null, "ii of F♯7", "tritone sub of V of Fmaj7", null]);
    $("#var-undo").click();
    expect(marks()).toEqual([null, "ii of C7", "V of Fmaj7", null]);
    // the key changed: the marks and the line named in it
    choose("#key", 2);
    expect(marks()).toEqual([null, "ii of D7", "V of Gmaj7", null]);
    expect(left()).toBe("Left without the applied chords: Dmaj7 Gmaj7");
    $("#var-again").click();
    expect(marks()).toEqual([null, null]);
    expect(left()).toBeNull();
    // the level changed: a start with a V going to I
    choose("#key", 0);
    choose("#var-start", 2);
    $('.seg button[data-level="tri"]').click();
    expect(strip()).toEqual(["Dm", "G", "C"]);
    expect(marks()).toEqual(["ii of G", "V of C", null]);
    expect(left()).toBe("Left without the applied chords: C");
  });

  it("marks a typed start, a chord read across, a held chord, a loop and a minor key", () => {
    type("Cmaj7 Am7 D7 Gm7 C7 Fmaj7");
    expect(marks()).toEqual([null, "ii of D7", "V of Gm7", "ii of C7", "V of Fmaj7", null]);
    expect(left()).toBe("Left without the applied chords: Cmaj7 Fmaj7");
    type("D7 Dm7 G7 Cmaj7");
    expect(marks()).toEqual(["V of G7, across Dm7", "ii of G7", "V of Cmaj7", null]);
    expect(tiles()[0].getAttribute("aria-label")).toMatch(/; the applied dominant of G7, across Dm7$/);
    expect(left()).toBe("Left without the applied chords: Cmaj7");
    // a held chord: both its tiles marked, named once in the line
    type("C7 C7 Fmaj7");
    expect(marks()).toEqual(["V of Fmaj7", "V of Fmaj7", null]);
    expect(left()).toBe("Left without the applied chords: Fmaj7");
    // a loop: the last chord leads round into the first
    type("Dm7 G7 Cmaj7 A7");
    expect(marks()).toEqual(["ii of G7", "V of Cmaj7", null, null]);
    expect(left()).toBe("Left without the applied chords: Cmaj7 A7");
    type("Dm7 G7 Cmaj7 A7", { loop: true });
    expect(marks()).toEqual(["ii of G7", "V of Cmaj7", null, "V of Dm7"]);
    expect(left()).toBe("Left without the applied chords: Cmaj7");
    // a minor key: its home chord before a dominant on IV is i → IV, not a ii
    type("Am7 D7 Bm7b5 E7", { loop: true });
    expect(marks()).toEqual(["ii of D7", null, "ii of E7", "V of Am7"]);
    type("Am7 D7 Bm7b5 E7", { loop: true, minor: true });
    expect(marks()).toEqual([null, null, "ii of E7", "V of Am7"]);
    expect(left()).toBe("Left without the applied chords: Am7 D7");
    // the minor start of the menu: E leads round into Am
    choose("#var-start", 4);
    expect(marks()).toEqual([null, null, "V of Am"]);
    expect(left()).toBe("Left without the applied chords: Am Dm");
  });

  it("a tile sounds its chord and shows it on the on-screen Exquis; Play and Stop", async () => {
    log.length = 0;
    pick(0);
    await settle();
    await new Promise((r) => setTimeout(r, 20));
    expect(log.filter(([k]) => k === "strike")).toHaveLength(1);
    expect(log.filter(([k]) => k === "show").map(([, n]) => n)).toEqual(["C"]);
    const play = $("#var-now .playbtn");
    play.click();
    await settle();
    expect(play.textContent).toBe("■ Stop");
    expect(play.getAttribute("aria-pressed")).toBe("true");
    play.click();
    expect(play.textContent).toBe("▶ Play");
    expect(log.at(-1)).toEqual(["stop"]);
    expect(all("#var-now .sc.now")).toHaveLength(0);
  });
});

// The page at the triad level: richer chords off as it opens (the moves that need more than triads and the parts after
// the cards hidden, Home and two ways back drawn and played), on at any level past Triads in the bar, by "Show them"
// under the cards or by a link to a part it shows; no checkbox of its own
describe("richer chords by the level in the bar (moves.html #richer-part)", () => {
  beforeEach(() => { location.hash = ""; load(); });
  afterEach(() => { stopPlayers(); });
  const shown = (sel) => !$(sel).hidden;
  it("opens at Triads: triads only, the richer moves and the parts hidden, the level shown", () => {
    expect($("#richer")).toBeNull();
    expect([shown("#move-resolution"), shown("#move-tritone-sub"), shown("#move-two-five-iv"), shown("#richer-part"),
      shown(".guide-bar .seg"), document.body.classList.contains("richer")]).toEqual([true, false, false, false, true, false]);
    expect(all("#cad-chords .sc b").map((b) => b.textContent)).toEqual(["C", "F", "G"]);
  });
  it("shows them all at Sevenths and Colour, and hides them back at Triads", () => {
    $('.seg button[data-level="sev"]').click();
    expect([shown("#move-tritone-sub"), shown("#richer-part"), document.body.classList.contains("richer")]).toEqual([true, true, true]);
    expect($("#move-resolution .nums").textContent).toBe("V7 → Imaj7");
    $('.seg button[data-level="col"]').click();
    expect([shown("#move-tritone-sub"), shown("#richer-part")]).toEqual([true, true]);
    $('.seg button[data-level="tri"]').click();
    expect([shown("#move-tritone-sub"), shown("#richer-part"), document.body.classList.contains("richer")]).toEqual([false, false, false]);
    expect($("#move-resolution .nums").textContent).toBe("V → I");
  });
  it("Show them picks Sevenths", () => {
    $("#richer-show").click();
    expect([$('.seg button[data-level="sev"]').getAttribute("aria-pressed"), shown("#richer-part")]).toEqual(["true", true]);
  });
  it("plays V → I with the tiles of V then I lit", async () => {
    $("#cad-moves .playbtn").click();
    await settle();
    expect(all("#cad-chords .sc").map((t) => t.classList.contains("now"))).toEqual([false, false, true]);
  });
  it("turns on for a link to a part it shows", () => {
    location.hash = "#reading";
    load();
    expect([$('.seg button[data-level="sev"]').getAttribute("aria-pressed"), shown("#richer-part")]).toEqual(["true", true]);
  });
});

// Piano or Tonnetz (the bar's second switch): the piano first; the Tonnetz draws every card's chords on one window of
// the grid (the same pads under each chord, the triangles of the chord filled), kept for the next visit and read back;
// the level switch untouched. Where each note lies is checked against the Python by scripts/guide_page_test.py
// ("tonnetz"); this checks that the switch draws it
describe("piano or Tonnetz (moves.html #view-seg)", () => {
  beforeEach(() => { location.hash = ""; localStorage.clear(); load(); });
  afterEach(() => { stopPlayers(); });
  const pressed = () => all("#view-seg button").map((b) => b.getAttribute("aria-pressed"));
  const grids = (card) => all(`${card} .pk svg`).map((s) => s.querySelectorAll(".tz-pad").length);
  it("starts on the piano, and draws the cards on the Tonnetz when asked, kept for the next visit", () => {
    expect(pressed()).toEqual(["true", "false"]);
    expect(all("#move-resolution .pk svg.tz")).toHaveLength(0);
    $('#view-seg [data-view="tonnetz"]').click();
    expect(pressed()).toEqual(["false", "true"]);
    expect(document.body.classList.contains("on-tonnetz")).toBe(true);
    expect(all("#move-resolution .pk svg.tz")).toHaveLength(2);
    const [g, c] = grids("#move-resolution");
    expect(g).toBe(c);                                                      // one window under both chords
    expect(all("#move-resolution .pk svg").map((s) => s.querySelectorAll(".tz-tri").length)).toEqual([1, 1]);
    expect($('.seg [data-level="tri"]').getAttribute("aria-pressed")).toBe("true");
    expect(localStorage.getItem("transcriptor.chordView")).toBe("tonnetz");
    load();
    expect([pressed(), all("#move-resolution .pk svg.tz").length]).toEqual([["false", "true"], 2]);
    $('#view-seg [data-view="piano"]').click();
    expect([all("#move-resolution .pk svg.tz").length, all("#move-resolution .pk svg .wk").length > 0]).toEqual([0, true]);
  });
  it("keeps the grid when a chord is tapped: only the sound and its highlight move", () => {
    $('#view-seg [data-view="tonnetz"]').click();
    const before = $("#move-resolution .pianos").innerHTML;
    all("#move-resolution .pk")[0].click();
    expect(all("#move-resolution .pk svg").map((s) => s.outerHTML).join("")).toBe(
      before.match(/<svg[\s\S]*?<\/svg>/g).join(""));
  });
});

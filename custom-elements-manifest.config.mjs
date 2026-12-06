// The elements' manifest (custom-elements.json, `npm run manifest`): the Custom Elements Manifest analyzer reads the
// pages' Lit elements and writes what each one takes and gives (its properties, events, slots, parts and the tokens it
// reads, from the JSDoc tags on its class) for editors and tools. scripts/manifest.test.mjs writes it again and
// compares it with the file committed.

// The events are those the class's @fires tags name: the analyzer also takes a variable's name for one (the view's
// send(type, detail) helper), which is not an event
const documentedEvents = {
  name: "documented-events",
  moduleLinkPhase({ moduleDoc }) {
    for (const d of moduleDoc.declarations || []) {
      if (d.events) d.events = d.events.filter((e) => e.description);
    }
  },
};

export default {
  globs: ["hearsight/webui/exquis_view.js", "hearsight/webui/piano_view.js", "hearsight/webui/instrument_panel.js"],
  outdir: ".",
  litelement: true,
  packagejson: false,   // package.json names it already ("customElements"); a run elsewhere (the test's) leaves it be
  plugins: [documentedEvents],
};

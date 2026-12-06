/* The guides' modules in a single-file build: the entry scripts/build_guides.mjs bundles into each built guide, with
   everything it imports (the music theory, its helpers, the notes' player, the instrument panel with its view, host
   and link, and Lit from its local copy) inlined, so that the one file works opened from disk.

   The method. A served guide imports these one by one (docs/guide_theory.js, docs/guide_exquis.js) from
   ../hearsight/webui/ or beside the page; the built one carries them in this module instead, which runs before
   DOMContentLoaded: it defines <instrument-panel> by importing it and hands theory.js, util.js and sound.js to
   GuideTheory.provide, in the order of GuideTheory.SHARED, which sets the globals the pages' own scripts read.
   Not loaded by a served guide.

   Limits: the player's smplr trial (?sound-engine=smplr) imports smplr's copy from beside the page, which the built
   file does not carry: there it plays the synth. */
import * as Util from "../hearsight/webui/util.js";
import * as Theory from "../hearsight/webui/theory.js";
import * as Sound from "../hearsight/webui/sound.js";
import "../hearsight/webui/instrument_panel.js";

GuideTheory.provide([Util, Theory, Sound]);

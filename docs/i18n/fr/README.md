# The site in French: how it is written

The catalogues here (`<page>.txt`, `_shared.txt`) hold the English pieces of each page and their French; how they are
made and checked is in `scripts/i18n.mjs` and the README ("Other languages"). These are the choices to keep, so that
every page reads as one site.

## Voice

- *Vous*, short sentences, the same plain and friendly tone as the English, for a beginner. Not a translation: say it
  as a French music teacher would, keeping the meaning, every fact and every link.
- French typography: a no-break space (U+00A0) before `:` `;` `?` `!`, the typographic apostrophe `’`, « guillemets »
  with no-break spaces inside when quoting words. Numbers as in French text (`1 000`, `0,5`) only in prose, never in
  code or figures' data.
- Keep every tag and attribute of the English piece (`<a href ...>`, `<em>`, `class`, `data-term` ...): `check` refuses a
  piece whose tags or links differ. The words inside a link or a chip are translated; the chip's `data-term` stays.
- `{name}` placeholders of the scripts' strings stay as they are, in the place French needs them.

## Note and chord names

Write them with letters, as in the English (C, F♯, B♭, Am7, G7, C/E): the reader chooses letters or Do Ré Mi in the bar
(Names menu), and with Do Ré Mi the page rewrites every name it shows (`GuideSite.watchNames`, `docs/guide_site.js`). So:
- a note name is a capital A to G standing alone or followed only by an accidental, a quality or numbers; never glue a
  letter to a French word (« C’est » is safe: the apostrophe stops it, but « A » alone as a word is not French: write
  « À »);
- "C major" → « C majeur », "A minor" → « A mineur », "the key of C" → « la tonalité de C » (shown « Do majeur »,
  « la tonalité de Do » with Do Ré Mi).
Roman numerals (I, IV, vi, ♭VII) stay as written.

## Words

The word for each notion is in [`../terms.tsv`](../terms.tsv), one column per language (the first form the one to
write, the others accepted); `node scripts/i18n.mjs terms fr` lists the pieces whose English uses a notion and whose
French none of its words. Two choices to keep in mind:
- "home", "home chord", "home note": « tonique », « accord de tonique », or a natural turn (« revenir au point de
  départ », « se poser »); « la maison » only now and then, as an image.
- "applied chord": « dominante secondaire » (« le II de… » for an applied ii).

The tabs: Départ, Notes, Accords, Boucles, Modes (Clair et sombre), Enchaînements (Les enchaînements qui marchent),
Carte (La carte des accords), Septièmes (Accords enrichis), Tonalités (Autres tonalités), Maths (Maths pour le
plaisir), Preuves (Ce qui est démontré).

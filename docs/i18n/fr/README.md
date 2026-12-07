# The site in French: how it is written

The catalogues here (`<page>.txt`, `_shared.txt`) hold the English pieces of each page and their French; how they are
made and checked is in `scripts/i18n.mjs` and the README ("Other languages"). These are the choices to keep, so that
every page reads as one site.

## Voice

- *Vous*, short sentences, the same plain and friendly tone as the English, for a beginner. No literal calque: say it
  as a French musician would, keeping the meaning and every link.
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

| English | Français |
|---|---|
| note, half step, whole step | note, demi-ton, ton |
| interval, third (major / minor), fourth, fifth, tritone, octave | intervalle, tierce (majeure / mineure), quarte, quinte, triton, octave |
| sharp, flat | dièse, bémol |
| pitch class | classe de hauteur |
| clock (the twelve notes in a circle) | horloge |
| circle of fifths, line of fifths | cycle des quintes, ligne des quintes |
| chord, triad, root | accord, triade, fondamentale |
| major chord, minor chord | accord majeur, accord mineur |
| arpeggio, block chords | arpège, accords plaqués |
| loop, progression | boucle, grille (d’accords) |
| home, home chord, home note | maison, accord maison, note maison (*tonique* when the English says tonic) |
| key (of a song), piano key | tonalité, touche |
| scale, mode, the modes' names | gamme, mode, ionien, dorien, phrygien, lydien, mixolydien, éolien, locrien |
| bright, dark | clair, sombre |
| borrowed chord, mode mixture | accord d’emprunt, emprunt modal |
| relative key, parallel key | tonalité relative, tonalité homonyme |
| numeral, Roman numerals | degré, chiffres romains |
| strong move, weak move | mouvement fort, mouvement faible |
| signpost, destination, connector (roles in a loop) | panneau, destination, relais |
| shuttle | navette |
| move (chord change), moves that work | enchaînement, les enchaînements qui marchent |
| cadence (authentic, plagal, deceptive) | cadence (parfaite, plagale, rompue) |
| dominant, subdominant, leading note, tendency tone | dominante, sous-dominante, sensible, note attractive |
| applied chord / secondary dominant, tritone substitution | accord de passage vers…, dominante secondaire, substitution tritonique |
| map of chords, Tonnetz | carte des accords, Tonnetz |
| flip (P, L, R) | bascule (P, L, R) |
| voice leading, voice | conduite des voix, voix |
| mediant, chromatic mediant | médiante, médiante chromatique |
| richer chords, seventh, colour note | accords enrichis, septième, note de couleur |
| diminished, half-diminished, augmented, suspended | diminué, demi-diminué, augmenté, suspendu |
| slash chord, inversion, voicing, bass | accord sur basse, renversement, disposition, basse |
| modulation, transposition, pentatonic | modulation, transposition, pentatonique |
| cycle, tour, torus, mirror, negative harmony | cycle, tour, tore, miroir, harmonie négative |
| figure, tap, play, listen for, try | figure, touchez, jouer, écoutez, essayez |
| Instrument (the panel), pads, Exquis | Instrument, pads, Exquis |
| not yet heard | pas encore écouté |
| Sketchpad | Carnet de croquis |

The tabs: Départ, Notes, Accords, Boucles, Modes (Clair et sombre), Enchaînements (Les enchaînements qui marchent),
Carte (La carte des accords), Septièmes (Accords enrichis), Tonalités (Autres tonalités), Maths (Maths pour le
plaisir), Preuves (Ce qui est démontré).

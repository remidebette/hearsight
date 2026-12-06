# Transcriptor on Android (minimal app)

Band mode's chords (BTC) and beats (Beat This!) in a native Android app, through ONNX Runtime Android
1.22, from the ONNX files `phone/export.py` writes. Kotlin, no AndroidX.

- **Live**: "Microphone", or "This phone": what other apps play (Android's AudioPlaybackCapture, which
  only an app can use; Android asks each time). Audio at 22,050 Hz in 23 ms blocks; a chord step every
  6,144 samples (~0.28 s) on the last 221,184; Beat This! on its own thread every 3rd step on the last
  10 s. What is shown is decided as on the PC, by a copy of band mode's display rules
  (`Display.kt`, from `models/band/live.py` with its command-line defaults, which read the models'
  probabilities): the beats peak-picked from Beat This!'s logits and kept at one tempo; the bar and
  beat from its downbeat probabilities; the chord of each beat from BTC's probabilities over the beat
  (each frame's 8 likeliest labels, float16 as on the PC), grouped by root and triad, a move the
  song's loops make often a little favoured, the predicted chord where BTC hesitates; a new chord
  shown at a bar start, on beat 3 or after winning 2 beats; a ▷ guess before that (smaller and grey:
  BTC's newest frame, or the chord that followed the last two times the last 16 beats' roots came);
  the chord held on a beat BTC calls "no chord" while the band plays, "N.C." only after a second of
  silence; bars counted from the first beat (beat 1 of 4/4 until the downbeats place the bar); the
  last chords decided; the tempo once the beats are steady.
  The key, as on the PC (`Key.kt`, a copy of hearsight's KeyTracker): from each beat's chord, shown
  once the music has settled on one ("A minor", "E Phrygian dominant"), with the scale it uses (a
  minor key's as natural minor); the chords are spelled in it (F♯ or G♭) and the chord shown has its
  numeral (vi, V7, ♭VII); BTC's major chord is turned minor where its probabilities say so once a key
  is shown, except a minor key's own major chords (♭III, V, ♭VI, ♭VII).
  The music theory it reads (each label's root, notes and triad, the loop's pull of each root move,
  the keys' profiles and chords, the scales, their spelling, tonality and numerals) comes from
  `display_tables.json`, written by `phone/display_ref.py` from the Python (push it again after
  each change: the app reads its format). Not ported: the scale's text and the notes added beside a
  minor key, the loop, extensions from the notes. The beats reach the display up to 2 steps later than on
  the PC (Beat This! runs every 3rd step).
- **Floating chord**: while it listens, a small window over other apps shows the chord with its
  numeral and the guess, the last chords, the key, bar · beat and the tempo, so the music app stays in front (a YouTube video stops in the background
  without a subscription). Android asks once ("Display over other apps") when the button
  "Floating chord" is first turned on. Drag it to move it; tap it to open the app. Some apps block
  capture of their sound (Spotify does; YouTube does not): the window then says "silence".
- **Bench**: `phone/bench.js`'s runs. Each model's speed with ONNX Runtime's CPU kernels (1 and 4
  threads) and XNNPACK (4 threads). Then band mode's live steps on a rendered clip, compared with the
  PC's live run of the same clip, with Beat This! every Nth step, at StreamingBand's 279 ms step or
  live.py's 93 ms one (`--ei hop 1`, compared with `<song>.ref-hop1.json` from
  `phone/export.py --hop-frames 1`). The live run also runs the display on the phone's own chords
  and beats and compares the chords it decides with the PC's (`<song>.display.json`): the share of
  beats with the same chord decided and of time with the same chord on screen, and the key shown
  (each change, and the share of beats with the same key and scale). Writes
  `bench-<time>-<what>.json` next to the models and logs to logcat (tag `Transcriptor`).
- The front end (`Frontend.kt`) is a copy of `phone/frontend.js`, which is checked against librosa and
  torchaudio by `phone/frontend_test.mjs`. The bench's "chords as on the PC" checks the copy.

## Build

Needs JDK 17, the Android SDK (platform 35, build-tools 35.0.0, platform-tools) and Gradle 8.11
(no Android Studio). `local.properties` holds `sdk.dir`, written with forward slashes
(`sdk.dir=C:/Users/<you>/AppData/Local/Android/Sdk`: backslashes get read as escapes); without it, set
`$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"`. Gradle 8.11 is not in the repository (no
wrapper): unzip `gradle-8.11.1-bin.zip` from gradle.org and call its `bin\gradle.bat`.

```powershell
$env:JAVA_HOME = "C:\Program Files\Eclipse Adoptium\jdk-17.0.21.9-hotspot"
cd phone\android; gradle assembleRelease
```

The release build is used for timings (a debuggable app runs slower). It is signed with the debug key.

## The display checked against the PC (JVM, no phone)

`phone/display_ref.py` runs `models/band/live.py` on the rendered clips with the phone's settings
(step 3 frames, look 3, no re-labelling) and saves its steps, the models' scores and what it showed
in `out/phone/display/`, then replays the same steps with `models/band/replay.py`'s replay (it
checks that it gives live.py's run back, and traces the key after every beat: tonality, note names,
the numeral of the chord shown), with `--no-probs`, and with harder scores (flattened and shuffled
probabilities with minor labels added, noisy downbeats: the clean rendered clips seldom reach those
rules). `--more NAME=DIR` replays other `live.py --steps` files the same way, each with its
`.probs.npz` beside it (the rendered band songs at live.py's command-line settings; the real
recordings, whose names it does not print). It also writes `display_tables.json` (to
`out/phone/display/` and `data/phone/`). The unit test `DisplayTest` feeds the steps and scores to
`Display.kt` and compares every decision field for field (beat, label, new line, stream time shown,
guess or not, quality shown), the bar of every beat and the chord voted for it, each change of the
key (live.py's `key_log`: beat, tonic, scale, notes) and the key traced after each beat, the beats
it peak-picks from the saved logits, and live.py's top-8 labels with float16 rounding:

```powershell
uv run --project models/band phone/display_ref.py --root C:\path\to\main\checkout   # in a worktree; --skip-live: replays only
uv run --project models/band phone/display_ref.py --skip-live --more rendered=out\band_probs\rendered_steps real=out\band_probs\real_steps
cd phone\android; gradle testReleaseUnitTest
```

In a git worktree, `models/band/btc` (ignored, fetched by the README setup) is missing: link it to
the main checkout's (`New-Item -ItemType Junction models\band\btc -Target <main>\models\band\btc`),
and run with the main checkout's band environment (`<main>\models\band\.venv\Scripts\python.exe
phone/display_ref.py --root <main>`) rather than `uv run`, which would build a new one.

The test is skipped when `out/phone/display` is missing, and a `--more` set's songs when the set was
not made (`rendered`: a line per song; `real`: totals only). The clips settle on one key early, so
the key's harder paths (a change of key, a scale corrected later, a home chord other than the tonic,
a minor key's own major chords kept major) are checked by the `--more` sets. A decision that
differs is named (the first one) before the counts are compared.

## Install and run (adb over USB or Wi-Fi)

```powershell
adb install -r app\build\outputs\apk\release\app-release.apk
adb shell am start -n org.hearsight.phone/.MainActivity   # once: creates its folder
$d = "/sdcard/Android/data/org.hearsight.phone/files"
foreach ($f in "btc_large.onnx","beat_this_final0.onnx","frontend.json","frontend.bin","display_tables.json","rock-C.f32","rock-C.ref.json","jazz-iiVI.f32","jazz-iiVI.ref.json","rock-C.ref-hop1.json","jazz-iiVI.ref-hop1.json") { adb push data\phone\$f $d/ }
foreach ($s in "rock-C","jazz-iiVI") { adb push out\phone\display\live\$s.json $d/$s.display.json }   # the PC's display
adb shell am start -n org.hearsight.phone/.MainActivity --es bench all   # or models / live
adb pull $d/bench-...json out\phone\
```

Bench options: `--es songs rock-C,jazz-iiVI`, `--es runtime XNN4,CPU4,CPU1`, `--es every 1,3`, `--ei hop 1`.
Keep the screen on while it runs: a dozing phone slows every run down.

"""Transcriptor's home page: live mode, study mode and the songs already studied, in the browser.

http://localhost:8767 (hearsight/webui/home.html) leads to:
  - live mode: starts a live tool on the PC's audio (band mode with YourMT3+ notes or the piano model's,
    or keys mode) and opens its page (hearsight/webui/index.html, served by the tool itself on 8766 or
    8765). A live tool started elsewhere is found on its port and opened the same way;
  - study mode (/study, hearsight/webui/study.html): drop an audio file, watch it being transcribed;
  - the songs already studied: each opens its study page (/song?name=), the live page in song mode,
    with no GPU at all. The test songs have one more version, their test reference: the notes, beats,
    chords, key and loop shapes the scores read, played with the recording (study_report.py --test);
  - the guides (its menu's Guides: /docs/start.html, the first tab of the journey, with notes.html, chords.html,
    loops.html, keys.html, moves.html, change.html, shapes.html, otherkeys.html, blues.html, jazz.html, chains.html and the page of proofs,
    proofs.html, text only; the sketchpad, sketch.html, and layouts.html in their Tools menu; theory.html, the old first page, sends its addresses
    on), served at their repository paths from a list of files, with the on-screen Exquis beside the text showing each chord played (docs/guide_exquis.js,
    the live page's own component). A guide served here is marked as inside the app: its <html lang="en" class="guide"> tag
    becomes <html lang="en" class="guide" data-app="Transcriptor"> (that one replacement, on the bytes; nothing else changes),
    and docs/guide.css then shows the app's menu in the bar every guide begins with (outside the app the menu
    is hidden and the name is plain text). No script or request is involved: the bar is right at first paint.
    /api/lights lights a guide's chords on the Exquis plugged into this PC (hearsight/exquis_lights.py), so that
    "Light my Exquis" works from a phone too: GET says whether a keyboard named Exquis is listed (nothing is
    opened), POST {"notes": [MIDI notes]} lights exactly those (0 to 127, at most 32; [] puts them out), from this
    computer's own pages only. The lights go out when the server stops.

Study mode runs, one song at a time (both models use the GPU):
  1. the file is converted to WAV (ffmpeg: MP3, FLAC, M4A, OGG... MuScriptor reads WAV only);
  2. scripts/study_transcribe.py: SheetSage2 for the key, beats, sections and chords, then MuScriptor
     for the notes (0.5 to 0.8 times the song's length on an RTX 3080 Ti, and about 15 s to load both);
  3. scripts/study_report.py --transcribed: the song's study data, <private>/out/study/data/<name>_transcribed.json.
A recording captured with live_piano.py --log (<private>/songs/<song>/capture.wav) can be sent the same way,
by name. Uploads are kept in <private>/out/study/uploads/; nothing leaves the computer.

A study page reads only the song's data (/api/song): facts, no page. When the data is missing, older
than study_report.DATA_VERSION or than the files it comes from (a transcription, a sheet's reference.mid),
the server makes it again first, on the CPU in a few seconds; the GPU steps are never run again for it.

A song in a recording's time can also play from its YouTube video: <private>/songs/<song>/youtube.json (an upload's
in <private>/out/study/uploads/<name>.youtube.json), {"id": video id, "offset": the video's time at the capture's 0:00},
sent with the song's data and written by the page (POST /api/youtube, from this computer's own pages only).
The page never hears the video: the analysis stays the capture's, placed on the video by that offset.

Progress comes from the steps' output, and within the notes step from the song's length (MuScriptor
reports nothing while it works), so the bar there is an estimate. Jobs live in memory: a restart
forgets the queue, not the songs made.

Standard library only for the server (and the study data's own modules); the steps and live tools run in
their own environments (uv).

Usage:
  uv run scripts/study_web.py [--port 8767] [--no-browser] [--host <this PC's home-network address>]

--host with the PC's home-network IPv4 address serves that network as well as this computer (still on localhost; another
computer opens http://<this PC's name>.local:8767, or the address): anyone on that network can then use the page
and its jobs. Name one address rather than 0.0.0.0, which also serves every other network the PC is on. Windows'
firewall must let this Python in on private networks. The live pages come along: the live tools serve this
computer alone (band mode in WSL can only be reached through Windows' localhost), so the app also listens on
their ports (8765, 8766) at that address and passes each connection on to the tool (relay), and the home page's
Open links use the address the page was opened by. Anyone on the network can then also use a live page's
Reset and tempo.
"""

import argparse
import collections
import itertools
import json
import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import wave
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight import exquis_lights, paths, songs  # noqa: E402
import study_report  # noqa: E402
from study_report import DATA, TRANSCRIBED  # noqa: E402

WEBUI = ROOT / "hearsight" / "webui"
SHARED = ("instrument_panel.js", "panel_host.js", "exquis_view.js", "exquis_pads.js", "exquis_link.js", "sound.js",
          "piano_view.js", "piano_keys.js", "theory.js", "theory_tables.js", "theory_triads.js", "theory_modes.js", "theory_shapes.js", "theory_prog.js", "util.js", "vendor/lit-core.min.js", "vendor/smplr.min.js", "tokens.css")
PAGES = {"/": "home.html", "/study": "study.html", "/song": "index.html", "/pages.css": "pages.css",
         **{f"/{name}": name for name in SHARED}}
# (a script must come as JavaScript: a browser refuses a module of another type, theory.js and util.js are modules)
KINDS = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}
# The guides at their repository paths, so that their relative links work as they do from a file: the pages of
# docs/, their shared stylesheets and the scripts they load (the theory guide's pages share theory_pages.css and .js;
# change.html reads the table of move counts, move_counts.js), their instrument samples when built (sounds/<name>.js: else 404, and they fetch
# them from the soundfont's site), the on-screen Exquis they show, the notes' player they play on (sound.js) and the
# music theory they read (theory.js, util.js) and the copy of Lit their import map names (vendor/lit-core.min.js,
# with smplr's, vendor/smplr.min.js, which the player imports for its trial; the design tokens they link, tokens.css;
# docs/guide_theory.js). A list: nothing else of the repository
GUIDE = re.compile(r"^/docs/([a-z0-9_]+\.html|guide\.css|guide_site\.js|guide_sound\.js|guide_exquis\.js|guide_theory\.js|next_counts\.js|sketch_music\.js|theory_pages\.(?:css|js)|move_counts\.js"
                   r"|sounds/[a-z0-9_]+\.js)$")
GUIDE_EXQUIS = {f"/hearsight/webui/{name}": WEBUI / name for name in SHARED}
# A guide page served by the app is marked so (docs/guide.css shows the app's menu then): its <html> tag, once
IN_APP = (b'<html lang="en" class="guide">', b'<html lang="en" class="guide" data-app="Transcriptor">')
UPLOADS = paths.OUT / "study" / "uploads"
STAGES = ("Prepare the audio", "Key, beats, sections and chords (SheetSage2)", "Notes (MuScriptor)", "Study data")
# For the progress bar, measured with half precision (PLAN.md, "MuScriptor large, made faster"): seconds per
# second of song (0.53 and 0.8 on two 4-minute songs, 0.47 on a 40 s clip), and seconds to load
NOTES_RATE, NOTES_LOAD_S, CHORDS_RATE, CHORDS_LOAD_S = 0.65, 12.0, 0.08, 10.0
MAX_UPLOAD = 1 << 30
NAME = re.compile(r"^[a-z0-9_]+$")
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
MAX_OFFSET = 24 * 3600.0  # s: the video's time at the capture's start, either way
MAX_LIT = 32  # notes a guide may light at once (its chords have up to 7)
# The live tools (README, "Live"): the band models with YourMT3+ notes or the piano model's, or keys mode
LIVE = {"band": {"port": 8766, "title": "Band mode", "cmd": ["uv", "run", "--project", "models/band", "models/band/live.py", "--web", "--notes"]},
        "piano": {"port": 8766, "title": "Band mode, piano notes",
                  "cmd": ["uv", "run", "--project", "models/band", "models/band/live.py", "--web", "--notes", "piano"]},
        "keys": {"port": 8765, "title": "Keys mode", "cmd": ["uv", "run", "scripts/live_piano.py", "--web"]}}


def guide_file(path):
    """The guide's file at that address, or None (off the list, or not there)."""
    m = GUIDE.fullmatch(path)
    f = ROOT / "docs" / m[1] if m else GUIDE_EXQUIS.get(path)
    return f if f is not None and f.is_file() else None


def guide_bytes(f):
    """A guide's file as the app serves it: a page with the app's mark (IN_APP), any other file as it is."""
    body = f.read_bytes()
    return body.replace(*IN_APP, 1) if f.suffix == ".html" else body


def step_env():
    """Each step picks its own environment (uv): this server's would only make uv warn."""
    return {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"} | {"PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"}


def safe_name(filename):
    """A song name from a file name ('My Song (live).mp3' -> 'my_song_live'), not yet used by a
    transcription, an upload or a song folder."""
    base = re.sub(r"[^a-z0-9]+", "_", Path(filename).stem.lower()).strip("_") or "song"
    for name in itertools.chain([base], (f"{base}_{i}" for i in itertools.count(2))):
        if not ((TRANSCRIBED / f"{name}.mid").exists() or (TRANSCRIBED / name).exists() or (UPLOADS / f"{name}.wav").exists()
                or (songs.SONGS / name).exists()):
            return name


def seconds(wav):
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


def audio_of(name):
    """The audio a transcription was made from: an upload, else the song's capture (the full-quality copy when
    there is one: the same recording, at 48 kHz in stereo)."""
    for f in (UPLOADS / f"{name}.wav", songs.SONGS / name / "capture_full.wav", songs.SONGS / name / "capture.wav"):
        if f.exists():
            return f
    return None


def youtube_file(song):
    """Where the song's YouTube video and offset are kept: its song folder, else beside its upload."""
    return songs.SONGS / song / "youtube.json" if (songs.SONGS / song).is_dir() else UPLOADS / f"{song}.youtube.json"


def youtube_of(song):
    """The song's video, {"id", "offset"}, or None (none set, or a file that doesn't read as one)."""
    f = youtube_file(song)
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        return {"id": d["id"], "offset": float(d.get("offset", 0.0))} if VIDEO_ID.match(str(d["id"])) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def set_youtube(stem, body):
    """Keep (or with "id" null, remove) the video of the song a page shows: (saved, error)."""
    song, kind = studied().get(stem, (None, None))
    if song is None or kind == "sheet":
        return None, "no song in a recording's time by that name"
    f = youtube_file(song)
    if body.get("id") is None:
        f.unlink(missing_ok=True)
        return {}, None
    offset = body.get("offset", 0.0)
    if not (VIDEO_ID.match(str(body["id"])) and isinstance(offset, (int, float)) and abs(offset) <= MAX_OFFSET):
        return None, "a video id of 11 letters, digits, - or _, and an offset in seconds"
    saved = {"id": body["id"], "offset": round(float(offset), 3)}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(saved) + "\n", encoding="utf-8")
    return saved, None


# ---------- the songs studied: their data, made again on the CPU when it's missing or old ----------

def studied():
    """Every song that has a study page, from its data or the files the data is made from:
    {stem: (song, kind)}, kind "sheet", "recording" (transcribed) or "test" (the test reference)."""
    out = {f"{p.stem}_transcribed": (p.stem, "recording") for p in TRANSCRIBED.glob("*.mid") if (TRANSCRIBED / p.stem / "chord.lab").exists()}
    out |= {f"{song}_test": (song, "test") for song in study_report.test_songs()}
    return out | {d.name: (d.name, "sheet") for d in songs.every() if (d / "reference.mid").exists()}


def stale(stem, song, kind):
    """Why the song's data must be made again, or None when it's current."""
    f = DATA / f"{stem}.json"
    if not f.exists():
        return "missing"
    made = f.stat().st_mtime
    if any(s.exists() and s.stat().st_mtime > made for s in study_report.sources(song, kind)):
        return "older than its sources"
    if summary(f).get("version") != study_report.DATA_VERSION:
        return "an older format"
    return None


_summaries, _building = {}, collections.defaultdict(threading.Lock)


def summary(f):
    """A data file's facts for the song list, read once per change of the file."""
    mtime = f.stat().st_mtime
    if f not in _summaries or _summaries[f][0] != mtime:
        d = json.loads(f.read_text(encoding="utf-8"))
        if (d.get("test") or {}).get("shapes"):  # a test song: the loop shape read from its agreed chart
            d["loop"] = d["test"]["shapes"]["loop"]
        _summaries[f] = (mtime, {"version": d.get("version"), "key": d.get("key", {}).get("key"), "tempo": d.get("tempo"),
                                 "length": d.get("length"), "bars": len(d.get("bars", [])),
                                 "sections": "".join(s["letter"] for s in d.get("sections", []) if s["letter"] != "–"),
                                 "loop": (d.get("loop") or {}).get("kind", "")})
    return _summaries[f][1]


def song_list():
    """The songs studied, each version on its own row, newest first: {name (the page's), song (the versions
    share it), title, kind, audio, modified, ready, heard (a test reference heard against its recording: the
    version its card opens first), and the data's key, tempo, length, bars, sections and loop shape when it has some}. A song's versions: from its sheet, from its recording, and the recordings sent again
    (safe_name made them my_song_2, my_song_3...)."""
    found = studied()
    bases = {song for song, _ in found.values()}
    out = []
    for stem, (song, kind) in found.items():
        f = DATA / f"{stem}.json"
        again = re.match(r"^(.+)_\d+$", song)
        base = again.group(1) if again and again.group(1) in bases else song
        row = {"name": stem, "song": base, "title": base.replace("_", " ").title(), "kind": kind,
               "audio": kind != "sheet" and audio_of(song) is not None, "ready": stale(stem, song, kind) is None,
               "modified": max(s.stat().st_mtime for s in study_report.sources(song, kind) if s.exists()),
               "heard": kind == "test" and (songs.SONGS / song / "trust.json").exists()}
        if f.exists():
            row |= {k: v for k, v in summary(f).items() if k != "version"}
        out.append(row)
    return sorted(out, key=lambda r: -r["modified"])


def song_data(stem):
    """The song's data for its page (made again first when needed), with its title and audio: (data, error)."""
    song, kind = studied().get(stem, (None, None))
    if song is None:
        return None, "no such song: send its audio to study mode first"
    with _building[stem]:  # one build per song at a time; the others wait for it
        if stale(stem, song, kind):
            if study_report.write(song, kind) is None:
                return None, "no pitched notes in it"
    data = json.loads((DATA / f"{stem}.json").read_text(encoding="utf-8"))
    # A song from a recording, or a test reference, is in the recording's time; one from a sheet in the MIDI's, so no
    # audio and no video
    timed = kind != "sheet"
    return data | {"audio": f"/audio/{song}" if timed and audio_of(song) else None, "timed": timed,
                   "youtube": youtube_of(song) if timed else None}, None


def recordings():
    """Songs captured with live_piano.py --log that have no transcription yet."""
    return [d.name for d in songs.every() if (d / "capture.wav").exists() and not (TRANSCRIBED / f"{d.name}.mid").exists()]


# ---------- study mode: transcribing songs ----------

class Job:
    ids = itertools.count(1)

    def __init__(self, name, source, raw=None):
        self.id, self.name, self.source, self.raw = next(Job.ids), name, source, raw
        self.status, self.stage, self.error, self.page, self.duration = "queued", 0, None, None, None
        self.created, self.started, self.stage_started, self.finished = time.time(), None, None, None
        self.log = collections.deque(maxlen=300)
        self.proc, self.cancelled = None, False

    def state(self):
        return {k: getattr(self, k) for k in ("id", "name", "source", "status", "stage", "error", "page", "duration",
                                              "created", "started", "stage_started", "finished")} | {"log": list(self.log)[-40:]}


class Studio:
    """The queue of songs to transcribe, run one at a time on a worker thread."""

    def __init__(self):
        self.jobs, self.todo, self.lock = [], queue.Queue(), threading.Lock()
        threading.Thread(target=self._work, daemon=True).start()

    def add(self, job):
        with self.lock:
            self.jobs.append(job)
        self.todo.put(job)
        return job

    def cancel(self, job_id):
        for job in self.jobs:
            if job.id == job_id and job.status in ("queued", "running"):
                job.cancelled = True
                if job.proc and job.proc.poll() is None:
                    job.proc.kill()
                if job.status == "queued":
                    job.status, job.finished = "cancelled", time.time()

    def state(self):
        with self.lock:
            jobs = [j.state() for j in self.jobs[-20:]]
        return {"jobs": jobs, "recordings": recordings(), "stages": STAGES,
                "rates": {"notes": NOTES_RATE, "notes_load": NOTES_LOAD_S, "chords": CHORDS_RATE, "chords_load": CHORDS_LOAD_S}}

    def _work(self):
        while True:
            job = self.todo.get()
            if job.cancelled:
                continue
            job.status, job.started = "running", time.time()
            try:
                self._run(job)
                job.status = "done"
            except Exception as e:  # shown on the page; the worker goes on with the next song
                job.status, job.error = ("cancelled", None) if job.cancelled else ("failed", str(e))
            job.finished = time.time()

    def _stage(self, job, i):
        job.stage, job.stage_started = i, time.time()

    def _step(self, job, cmd, on_line=None):
        """Run one step, its output into the job's log; raises with the last lines when it fails."""
        job.proc = subprocess.Popen(cmd, cwd=ROOT, env=step_env(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, encoding="utf-8", errors="replace")
        for line in job.proc.stdout:
            line = line.rstrip()
            if line:
                job.log.append(line)
                if on_line:
                    on_line(line)
        if job.proc.wait():
            raise RuntimeError(f"{STAGES[job.stage]} stopped (exit code {job.proc.returncode}): " + " / ".join(list(job.log)[-3:]))

    def _run(self, job):
        self._stage(job, 0)
        if job.source == "upload":
            wav = UPLOADS / f"{job.name}.wav"
            try:
                self._step(job, ["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(job.raw), "-vn", "-ar", "44100", str(wav)])
            except RuntimeError:
                wav.unlink(missing_ok=True)
                raise RuntimeError("cancelled" if job.cancelled else "Couldn't read the file as audio: " + job.log[-1]) from None
            finally:
                job.raw.unlink(missing_ok=True)
            target = str(wav)
        else:
            wav, target = songs.SONGS / job.name / "capture.wav", job.name
        job.duration = seconds(wav)
        self._stage(job, 1 if not (TRANSCRIBED / job.name / "chord.lab").exists() else 2)
        done_chords = re.compile(rf"^{re.escape(job.name)}: [\d.]+ s, peak")

        def on_line(line):
            if job.stage == 1 and (done_chords.match(line) or line.startswith("[muscriptor]")):
                self._stage(job, 2)
        self._step(job, ["uv", "run", "--project", "models/muscriptor", "scripts/study_transcribe.py", target], on_line)
        self._stage(job, 3)
        self._step(job, ["uv", "run", "scripts/study_report.py", job.name, "--transcribed"])
        job.page = f"{job.name}_transcribed"


# ---------- live mode: the live tools, started from the page ----------

class Live:
    """The live tools started from the home page (one per port), and those found running on their port."""

    def __init__(self):
        self.procs, self.logs = {}, {}

    @staticmethod
    def answers(port):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=0.3):
                return True
        except OSError:
            return False

    def state(self):
        out = {}
        ports = {spec["port"] for spec in LIVE.values()}
        up = {port: self.answers(port) for port in ports}
        for mode, spec in LIVE.items():
            proc = self.procs.get(mode)
            ours = proc is not None and proc.poll() is None
            out[mode] = {"title": spec["title"], "port": spec["port"], "ours": ours, "ready": ours and up[spec["port"]],
                         "starting": ours and not up[spec["port"]], "command": " ".join(spec["cmd"]),
                         "elsewhere": not ours and up[spec["port"]] and not any(
                             p.poll() is None for m, p in self.procs.items() if LIVE[m]["port"] == spec["port"]),
                         "exit": proc.returncode if proc is not None and not ours else None,
                         "log": list(self.logs.get(mode, []))[-12:]}
        return out

    def start(self, mode):
        port = LIVE[mode]["port"]
        if self.answers(port) or any(p.poll() is None for m, p in self.procs.items() if LIVE[m]["port"] == port):
            return "its port is taken: stop the live tool there first"
        log = self.logs[mode] = collections.deque(maxlen=200)
        proc = self.procs[mode] = subprocess.Popen(LIVE[mode]["cmd"], cwd=ROOT, env=step_env(), stdout=subprocess.PIPE,
                                                   stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        threading.Thread(target=lambda: [log.append(line.rstrip()) for line in proc.stdout], daemon=True).start()
        return None

    def stop(self, mode):
        proc = self.procs.get(mode)
        if proc is not None and proc.poll() is None:
            # uv runs the tool as its child: end the whole tree
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True) if os.name == "nt" else proc.terminate()

    def stop_all(self):
        for mode in list(self.procs):
            self.stop(mode)


# ---------- the server ----------

def serve(studio, live, port, host="127.0.0.1", lights=None):
    lights = lights or exquis_lights.Lights()  # opens the keyboard only when a page first asks to light it
    name = socket.gethostname().lower()
    own_names = {"localhost", "127.0.0.1", name, f"{name}.local"}   # the names this computer's pages come from
    if host != "127.0.0.1":   # its addresses on the network too, for a page opened by number
        own_names |= {host, *socket.gethostbyname_ex(name)[2]} - {"0.0.0.0"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, body, kind, code=200):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, data, code=200):
            self.send(json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8", code)

        def send_file(self, f, kind):
            """With byte ranges, so the audio player can seek."""
            size = f.stat().st_size
            start, end = 0, size - 1
            m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
            if m and (m[1] or m[2]):
                start, end = (int(m[1]), int(m[2]) if m[2] else size - 1) if m[1] else (size - int(m[2]), size - 1)
            end = min(end, size - 1)
            self.send_response(206 if m else 200)
            self.send_header("Content-Type", kind)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(end - start + 1))
            if m:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.end_headers()
            with f.open("rb") as fh:
                fh.seek(start)
                left = end - start + 1
                try:
                    while left > 0 and (chunk := fh.read(min(left, 1 << 20))):
                        self.wfile.write(chunk)
                        left -= len(chunk)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    pass

        def do_GET(self):
            url = urllib.parse.urlparse(self.path)
            path = urllib.parse.unquote(url.path)
            args = urllib.parse.parse_qs(url.query)
            if path in PAGES:
                self.send((WEBUI / PAGES[path]).read_bytes(), f"{KINDS[Path(PAGES[path]).suffix]}; charset=utf-8")
            elif guide := guide_file(path):
                self.send(guide_bytes(guide), f"{KINDS[guide.suffix]}; charset=utf-8")
            elif path == "/api/lights":
                self.send_json(lights.state())
            elif path == "/api/state":
                self.send_json(studio.state())
            elif path == "/api/songs":
                self.send_json(song_list())
            elif path == "/api/song":
                stem = args.get("name", [""])[0]
                data, error = song_data(stem) if NAME.match(stem) else (None, "no such song")
                self.send_json(data if data else {"error": error}, 200 if data else 404)
            elif path == "/api/live":
                self.send_json(live.state())
            elif path.startswith("/audio/") and NAME.match(path[7:]) and audio_of(path[7:]):
                self.send_file(audio_of(path[7:]), "audio/wav")
            else:
                self.send_error(404)

        def do_POST(self):
            url = urllib.parse.urlparse(self.path)
            args = urllib.parse.parse_qs(url.query)
            if url.path == "/api/upload":  # raw file body; ?filename=
                length = int(self.headers.get("Content-Length", 0))
                filename = args.get("filename", ["song"])[0]
                if not 0 < length <= MAX_UPLOAD:
                    return self.send_json({"error": "empty or too large"}, 400)
                name = safe_name(args.get("name", [filename])[0] or filename)
                UPLOADS.mkdir(parents=True, exist_ok=True)
                raw = UPLOADS / f"{name}.upload{Path(filename).suffix.lower()}"
                with raw.open("wb") as fh:
                    left = length
                    while left > 0 and (chunk := self.rfile.read(min(left, 1 << 20))):
                        fh.write(chunk)
                        left -= len(chunk)
                self.send_json({"id": studio.add(Job(name, "upload", raw)).id, "name": name})
            elif url.path == "/api/recording":  # ?name= a song folder with capture.wav
                name = args.get("name", [""])[0]
                if not (NAME.match(name) and (songs.SONGS / name / "capture.wav").exists()):
                    return self.send_json({"error": "no such recording"}, 404)
                self.send_json({"id": studio.add(Job(name, "recording")).id, "name": name})
            elif url.path == "/api/youtube":  # ?name= a song's page; JSON body {"id", "offset"}, or {"id": null}
                # Only this computer's own pages (by localhost, or by its name on the home network): a JSON body
                # can't come from another site's form, and a page elsewhere sends its own Origin
                origin = self.headers.get("Origin")
                if origin and (urllib.parse.urlparse(origin).hostname or "").lower() not in own_names:
                    return self.send_json({"error": "not from this computer's pages"}, 403)
                if not self.headers.get("Content-Type", "").startswith("application/json"):
                    return self.send_json({"error": "a JSON body"}, 415)
                stem = args.get("name", [""])[0]
                try:
                    body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 4096)) or b"{}")
                except ValueError:
                    return self.send_json({"error": "a JSON body"}, 400)
                saved, error = set_youtube(stem, body) if NAME.match(stem) and isinstance(body, dict) else (None, "no such song")
                self.send_json(saved if error is None else {"error": error}, 200 if error is None else 400)
            elif url.path == "/api/lights":  # JSON body {"notes": [MIDI notes]}: lit exactly, [] puts them out
                origin = self.headers.get("Origin")  # this computer's own pages only, as for /api/youtube
                if origin and (urllib.parse.urlparse(origin).hostname or "").lower() not in own_names:
                    return self.send_json({"error": "not from this computer's pages"}, 403)
                if not self.headers.get("Content-Type", "").startswith("application/json"):
                    return self.send_json({"error": "a JSON body"}, 415)
                try:
                    notes = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 4096)) or b"{}").get("notes")
                except (ValueError, AttributeError):
                    notes = None
                if not (isinstance(notes, list) and len(notes) <= MAX_LIT
                        and all(type(n) is int and 0 <= n < exquis_lights.MIDI_NOTES for n in notes)):
                    return self.send_json({"error": f"notes: a list of at most {MAX_LIT} MIDI notes, 0 to 127"}, 400)
                lit = lights.want(notes)
                self.send_json(lights.state(), 200 if lit else 503)
            elif url.path == "/api/cancel":
                studio.cancel(int(args.get("id", ["0"])[0]))
                self.send_json({})
            elif url.path in ("/api/live/start", "/api/live/stop"):
                mode = args.get("mode", [""])[0]
                if mode not in LIVE:
                    return self.send_json({"error": "no such mode"}, 404)
                error = live.start(mode) if url.path.endswith("start") else live.stop(mode)
                self.send_json({"error": error} if error else {}, 409 if error else 200)
            else:
                self.send_error(404)

    httpd = QuietServer((host, port), Handler)
    httpd.daemon_threads = True
    return httpd


class QuietServer(ThreadingHTTPServer):
    """A browser that leaves while it is answered (a page reloaded or closed during its poll of /api/live, an
    audio seek) is no fault of the app: its traceback is not printed. Any other error still is."""

    def handle_error(self, request, client_address):
        if isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionAbortedError, ConnectionResetError)):
            return
        super().handle_error(request, client_address)


def relay(host, port, target=("127.0.0.1", None)):
    """The live page on the home network: a socket on host:port whose connections are passed on, bytes as they
    come, to this computer's own port (target, by default the same port on 127.0.0.1), where the live tool
    serves its page to this computer alone. Whatever the tool is (keys mode on Windows, band mode in WSL, whose
    port only Windows' localhost reaches), and its events stream on as they do here. When nothing answers there,
    the connection is closed. Returns the listening socket (closing it stops the relay)."""
    target = (target[0], target[1] or port)
    listener = socket.create_server((host, port))

    def pipe(src, dst):
        try:
            while data := src.recv(65536):
                dst.sendall(data)
        except OSError:
            pass
        finally:
            for s in (src, dst):   # one side ended: end both, so the other pipe returns too
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def accept():
        while True:
            try:
                client, _ = listener.accept()
            except OSError:   # the listener was closed
                return
            try:
                upstream = socket.create_connection(target, timeout=2)
                upstream.settimeout(None)
            except OSError:   # no live tool on that port
                client.close()
                continue
            for a, b in ((client, upstream), (upstream, client)):
                threading.Thread(target=pipe, args=(a, b), daemon=True).start()

    threading.Thread(target=accept, daemon=True).start()
    return listener


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8767)
    ap.add_argument("--no-browser", action="store_true", help="don't open the page in the browser")
    ap.add_argument("--host", default="127.0.0.1", help="this PC's home-network address: serve that network too (see the docstring)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if not shutil.which("ffmpeg"):
        print("ffmpeg isn't on the PATH: uploads other than WAV can't be converted")
    studio, live, lights = Studio(), Live(), exquis_lights.Lights()
    httpd = serve(studio, live, args.port, args.host, lights)
    if args.host not in ("127.0.0.1", "0.0.0.0"):
        # this computer's own address too (localhost, as before --host), with the same songs, jobs and live tools
        own = serve(studio, live, args.port, "127.0.0.1", lights)
        threading.Thread(target=own.serve_forever, daemon=True).start()
        for port in sorted({spec["port"] for spec in LIVE.values()}):   # the live pages, from the home network
            try:
                relay(args.host, port)
            except OSError as e:
                print(f"The live page on port {port} can't be reached from the home network: {e}")
    url = f"http://localhost:{args.port}"   # what this PC opens
    lan = f", on the home network http://{socket.gethostname().lower()}.local:{args.port}" if args.host != "127.0.0.1" else ""
    print(f"Transcriptor: {url}{lan}  (Ctrl+C to stop)", flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        for job in studio.jobs:
            studio.cancel(job.id)
        live.stop_all()
    finally:
        lights.close()


if __name__ == "__main__":
    main()

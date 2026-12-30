"""Render chapters in parallel, skip unchanged ones, then join video, narration and captions."""

import hashlib
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import imageio_ffmpeg
import numpy as np
import soundfile as sf

from . import voice
from .project import BUILD, PROJECT, ROOT, chapter_file

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
QUALITY = {"draft": ("854,480", 15), "final": ("1920,1080", 30)}
RATE = 24000  # Kokoro's sample rate


def workers():
    return int(os.environ.get("KIT_WORKERS", max(2, min(6, (os.cpu_count() or 4) // 2))))


def _stamp(chapter, beats, quality):
    """Changes whenever anything that affects this chapter's pixels or timing changes."""
    h = hashlib.sha256(quality.encode())
    shared = [ROOT / "kit" / f for f in ("look.py", "scene.py", "stage.py")] + sorted(PROJECT.glob("*.py"))
    for path in [*shared, chapter_file(chapter)]:
        h.update(path.read_bytes())
    for b in beats:
        h.update(f"{b.id}|{b.ask}|{voice.wav_path(b).name}|".encode())
    return h.hexdigest()


def folder(chapter, quality):
    return BUILD / quality / chapter


def video(chapter, quality):
    return next((p for p in folder(chapter, quality).rglob("Chapter.mp4") if "partial" not in str(p)), None)


def marks(chapter, quality):
    return json.loads((folder(chapter, quality) / "marks.json").read_text())


def pace(notes):
    """Average seconds between new motions; those within half a second count once."""
    count, last = 0, -1.0
    for at in notes["moves"]:
        if at - last >= 0.5:
            count, last = count + 1, at
    return notes["length"] / max(count, 1)


def is_fresh(chapter, beats, quality):
    stamp = folder(chapter, quality) / "stamp"
    return (stamp.exists() and stamp.read_text() == _stamp(chapter, beats, quality)
            and video(chapter, quality) is not None)


def _explain(log, chapter):
    """The useful part of a Manim traceback: the chapter line that failed, and the error."""
    plain = re.sub(r"[│╭╮╰╯─]", " ", re.sub(r"\x1b\[[0-9;]*m", "", log))
    lines = [re.sub(r"\s+", " ", x).strip() for x in plain.splitlines()]
    where, here = [], False
    for x in lines:
        if re.search(r"\.py:\d+", x):
            here = f"{chapter}.py:" in x
        elif here and x.startswith("❱"):
            where.append(f"{chapter}.py line {x[1:].strip()}")
    end = [x for x in lines if re.match(r"[\w.]*(Error|Exception|Exit)\b", x)]
    return "\n    ".join([*where[-2:], *(end[-1:] or lines[-8:])])


def _render(chapter, beats, quality):
    out = folder(chapter, quality)
    out.mkdir(parents=True, exist_ok=True)
    (out / "stamp").unlink(missing_ok=True)
    size, fps = QUALITY[quality]
    run = subprocess.run(
        [sys.executable, "-W", "ignore", "-m", "manim", "render", "-r", size, "--fps", str(fps), "--disable_caching",
         "--progress_bar", "none", "--media_dir", str(out), str(chapter_file(chapter)), "Chapter"],
        cwd=ROOT, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(ROOT), "COLUMNS": "220"})
    (out / "log.txt").write_text(run.stdout + run.stderr)
    if run.returncode or video(chapter, quality) is None:
        return f"{chapter} FAILED (full log: {(out / 'log.txt').relative_to(ROOT)})\n    {_explain(run.stdout + run.stderr, chapter)}"
    (out / "stamp").write_text(_stamp(chapter, beats, quality))
    return None


def render(chapters, quality):
    """Render the stale chapters. Every failure is reported at once, not just the first."""
    stale = [(c, b) for c, b in chapters.items() if not is_fresh(c, b, quality)]
    with ThreadPoolExecutor(workers()) as pool:
        failures = [f for f in pool.map(lambda x: _render(*x, quality), stale) if f]
    return [c for c, _ in stale], failures


def _clock(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def _captions(text, start, length):
    """Split into sentences, then into lines short enough to read, timed by length."""
    parts = []
    for sentence in re.split(r"(?<=[.?!:])\s+", text):
        words = sentence.split()
        size = max(1, -(-len(sentence) // 84))
        step = -(-len(words) // size)
        parts += [" ".join(words[i:i + step]) for i in range(0, len(words), step)]
    total = sum(map(len, parts))
    for part in parts:
        span = length * len(part) / total
        yield start, start + span, part
        start += span


def join(chapters, quality, out):
    """Place every clip at its exact time on one audio track, so sync cannot drift between chapters."""
    out.parent.mkdir(parents=True, exist_ok=True)
    clips, captions, offset = [], [], 0.0
    videos = [video(c, quality) for c in chapters]
    for (chapter, beats), path in zip(chapters.items(), videos):
        for beat, mark in zip(beats, marks(chapter, quality)["beats"]):
            samples, _ = sf.read(str(voice.wav_path(beat)), dtype="float32")
            clips.append((round((offset + mark["start"]) * RATE), samples))
            captions += _captions(beat.caption, offset + mark["start"], len(samples) / RATE)
        offset += imageio_ffmpeg.count_frames_and_secs(str(path))[0] / QUALITY[quality][1]
    track = np.zeros(int(offset * RATE) + RATE, dtype="float32")
    for at, samples in clips:
        track[at:at + len(samples)] += samples[:len(track) - at]
    sf.write(str(BUILD / "narration.wav"), track[:int(offset * RATE)], RATE)

    srt = out.with_suffix(".srt")
    srt.write_text("\n".join(f"{i}\n{_clock(a)} --> {_clock(b)}\n{text}\n"
                             for i, (a, b, text) in enumerate(captions, 1)))
    listing = BUILD / "concat.txt"
    listing.write_text("".join(f"file '{v}'\n" for v in videos))
    tmp = out.with_suffix(".tmp.mp4")
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                    "-i", str(BUILD / "narration.wav"), "-i", str(srt), "-map", "0:v", "-map", "1:a", "-map", "2:0",
                    "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac",
                    "-b:a", "160k", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
                    "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(out)
    return offset

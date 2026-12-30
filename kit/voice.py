"""Kokoro text-to-speech, cached by text, plus a speech-to-text check of the result."""

import contextlib
import difflib
import fcntl
import hashlib
import json
import os
import re
import tempfile
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import soundfile as sf

from .project import AUDIO, BUILD

VOICE, SPEED = "am_michael", 1.1
# Shared by every clone and worktree, so the 340 MB model is downloaded once per machine.
CACHE = Path(os.environ.get("KIT_CACHE", Path.home() / ".cache" / "paper-video"))
# v1.1 of the files is the same voice, but also reports when each sound is spoken.
MODEL = "v1.1"
RELEASE = f"https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-{MODEL}/"
MODELS = {
    "kokoro-v1.0.onnx": "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}


def _sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def ensure_models():
    (CACHE / MODEL).mkdir(parents=True, exist_ok=True)
    for name, digest in MODELS.items():
        target = CACHE / MODEL / name
        if target.exists():
            continue
        print(f"downloading {name} to {CACHE}", flush=True)
        # A private temp file plus an atomic rename keeps parallel agents from clobbering each other.
        fd, tmp = tempfile.mkstemp(dir=CACHE, suffix=".part")
        os.close(fd)
        try:
            urllib.request.urlretrieve(RELEASE + name, tmp)
            if _sha256(tmp) != digest:
                raise SystemExit(f"{name}: checksum mismatch, download again")
            os.replace(tmp, target)
        finally:
            Path(tmp).unlink(missing_ok=True)


@contextlib.contextmanager
def _turn():
    """One voice job at a time, so a draft waits for the background run instead of racing it."""
    BUILD.mkdir(parents=True, exist_ok=True)
    with (BUILD / "voice.lock").open("w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def wav_path(beat):
    key = hashlib.sha256(f"{MODEL}|{VOICE}|{SPEED}|{beat.spoken}".encode()).hexdigest()[:16]
    return AUDIO / f"{key}.wav"


def seconds(beat):
    return sf.info(str(wav_path(beat))).duration


def _plain(text):
    return re.sub(r"[^\w]", "", text.lower())


def when(beat, phrase, after=0.0):
    """Seconds into the beat at which the voice starts saying `phrase`, no earlier than `after`."""
    words = json.loads(wav_path(beat).with_suffix(".json").read_text())
    want = [w for w in map(_plain, beat.pronounced(phrase).split()) if w]
    have = [_plain(w) for w, _ in words]
    found = [words[i][1] for i in range(len(have) - len(want) + 1) if have[i:i + len(want)] == want]
    later = [s for s in found if s >= after]
    if not want or not later:
        raise ValueError(f"beat {beat.id!r} never says {phrase!r}" + (" after the previous cue" if found else "")
                         + f"; it says: {beat.spoken}")
    return later[0]


def _word_times(text, sounds):
    """[[word, start]] from per-sound timings. The voice may run words together, so line them up by sound."""
    words = [w for w in text.split() if _plain(w)]
    spelled, owner = "", []
    for i, word in enumerate(words):
        part = re.sub(r"\s", "", _kokoro.tokenizer.phonemize(word, "en-us"))
        spelled += part
        owner += [i] * len(part)
    sounds = [s for s in sounds if not s.phoneme.isspace()]
    starts = {}
    match = difflib.SequenceMatcher(None, spelled, "".join(s.phoneme for s in sounds), autojunk=False)
    for a, b, size in match.get_matching_blocks():
        for k in range(size):
            starts.setdefault(owner[a + k], sounds[b + k].start)
    out, last = [], 0.0
    for i, word in enumerate(words):  # a word with no matching sound takes the time of the one before it
        last = max(last, starts.get(i, last))
        out.append([word, round(last, 3)])
    return out


_kokoro = None


def _load():
    global _kokoro
    from kokoro_onnx import Kokoro

    _kokoro = Kokoro(str(CACHE / MODEL / "kokoro-v1.0.onnx"), str(CACHE / MODEL / "voices-v1.0.bin"))


def _synthesize(job):
    text, path = job
    samples, rate, sounds = _kokoro.create_timed(text, voice=VOICE, speed=SPEED, lang="en-us")
    Path(path).with_suffix(".json").write_text(json.dumps(_word_times(text, sounds)))
    tmp = f"{path}.{os.getpid()}.tmp"
    sf.write(tmp, samples, rate, format="WAV", subtype="PCM_16")
    os.replace(tmp, path)


def synthesize(beats, workers=2):
    """Make every missing clip. Returns how many were new."""
    AUDIO.mkdir(parents=True, exist_ok=True)
    if all(wav_path(b).exists() for b in beats):
        return 0
    with _turn():
        return _synthesize_missing(beats, workers)


def _synthesize_missing(beats, workers):
    jobs = {str(wav_path(b)): b.spoken for b in beats if not wav_path(b).exists()}
    if not jobs:
        return 0
    ensure_models()
    todo = sorted(((text, path) for path, text in jobs.items()), key=lambda j: -len(j[0]))
    with ProcessPoolExecutor(min(workers, len(todo)), initializer=_load) as pool:
        list(pool.map(_synthesize, todo))
    return len(todo)


def _norm(text):
    text = text.lower().replace("%", " percent ")
    return re.sub(r"[^a-z0-9]", "", text)


def _transcribe(beats):
    store = BUILD / "heard.json"
    heard = json.loads(store.read_text()) if store.exists() else {}
    todo = [b for b in beats if wav_path(b).name not in heard]
    if todo:
        from faster_whisper import WhisperModel
        from scipy.signal import resample_poly

        try:  # skip the slow online check when the model is already here
            model = WhisperModel("small.en", compute_type="int8", local_files_only=True)
        except Exception:
            model = WhisperModel("small.en", compute_type="int8")
        for b in todo:
            audio, rate = sf.read(str(wav_path(b)), dtype="float32")
            # Pass samples, not a filename: faster-whisper's file loader breaks on newer PyAV.
            segments, _ = model.transcribe(resample_poly(audio, 16000, rate).astype("float32"), beam_size=1)
            heard[wav_path(b).name] = " ".join(s.text.strip() for s in segments)
        store.write_text(json.dumps(heard, indent=1))
    return heard


def listen(beats, threshold=0.85):
    """Transcribe each clip and return [(score, beat, heard)] for the ones that sound wrong."""
    with _turn():
        heard = _transcribe(beats)
    bad = []
    for b in beats:
        got = heard[wav_path(b).name]
        score = max(difflib.SequenceMatcher(None, _norm(t), _norm(got), autojunk=False).ratio()
                    for t in (b.spoken, b.caption))
        if score < threshold:
            bad.append((score, b, got))
    return bad

"""Paths and the storyboard: the single source for narration, visuals and sources."""

import ast
import os
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
PROJECT = (ROOT / os.environ.get("KIT_PROJECT", "video")).resolve()
BUILD = ROOT / "build" / PROJECT.name
AUDIO = BUILD / "audio"
# The real video is delivered; examples stay in build/.
FINAL = ROOT / "out" / "final" if PROJECT == ROOT / "video" else BUILD / "final"

WORDS_PER_SECOND = 3.1  # Kokoro am_michael at the kit's speed
MAX_BEAT_WORDS = 32  # about 10 seconds
MIN_SENTENCE = 11  # words in a typical sentence; shorter sounds choppy and slows the pace
KINDS = {
    "live": "a quantity changes and the picture responds: slider, simulation, moving point",
    "picture": "a diagram, chart or scene builds or transforms",
    "equation": "symbols are the main thing on screen",
    "text": "words are the main thing on screen: titles, lists, quotes",
}
MIN_LIVE, MAX_SYMBOLS = 0.30, 0.35  # share of beats
NUMBERS = re.compile(
    r"\d|\b(percent|million|billion|trillion|times (?:faster|more|fewer|better|larger|smaller))\b", re.I)


@dataclass
class Beat:
    id: str
    chapter: str
    say: str
    show: str = ""
    kind: str = ""
    ask: bool = False
    source: str = ""
    pronounce: dict = field(default_factory=dict)

    @property
    def caption(self):
        """What the viewer reads: {shown|spoken} -> shown."""
        return re.sub(r"\{([^|{}]*)\|[^{}]*\}", r"\1", self.say)

    @property
    def spoken(self):
        """What Kokoro reads: {shown|spoken} -> spoken, then the [pronounce] table."""
        return self.pronounced(re.sub(r"\{[^|{}]*\|([^{}]*)\}", r"\1", self.say))

    def pronounced(self, text):
        for word, sound in self.pronounce.items():
            text = re.sub(rf"(?<!\w){re.escape(word)}(?!\w)", lambda _: sound, text)
        return text


@dataclass
class Storyboard:
    title: str
    chapters: dict  # chapter id -> list[Beat], in playback order
    minutes: float = 4.0

    @property
    def beats(self):
        return [b for beats in self.chapters.values() for b in beats]


def load():
    data = tomllib.loads((PROJECT / "storyboard.toml").read_text())
    say_as = data.get("pronounce", {})
    chapters = {}
    for ch in data.get("chapter", []):
        if ch["id"] in chapters:
            raise SystemExit(f"storyboard: chapter id {ch['id']!r} is used twice")
        chapters[ch["id"]] = [
            Beat(b["id"], ch["id"], " ".join(b["say"].split()), b.get("show", ""), b.get("kind", ""),
                 b.get("ask", False), b.get("source", ""), say_as)
            for b in ch.get("beat", [])]
    return Storyboard(data.get("title", ""), chapters, data.get("minutes", 4.0))


def chapter_file(chapter):
    return PROJECT / "chapters" / f"{chapter}.py"


def lint(board):
    """Return (errors, warnings) for the storyboard alone, before any rendering."""
    errors, warnings, seen = [], [], set()
    if not board.title:
        errors.append("title is empty")
    if not board.beats:
        errors.append("no beats yet")
    for b in board.beats:
        if b.id in seen:
            errors.append(f"{b.id}: beat id used twice")
        seen.add(b.id)
        if not b.show.strip():
            errors.append(f"{b.id}: `show` is empty; say what moves on screen")
        if b.kind not in KINDS:
            errors.append(f"{b.id}: `kind` must be one of {', '.join(KINDS)}")
        if NUMBERS.search(b.caption) and not b.source.strip():
            errors.append(f"{b.id}: states a number but has no `source` (section/table, or 'illustrative')")
        words = len(b.spoken.split())
        if words > MAX_BEAT_WORDS:
            warnings.append(f"{b.id}: {words} words (~{words / WORDS_PER_SECOND:.0f}s) on one idea; split it")
    if board.beats:
        n = len(board.beats)
        live = sum(b.kind == "live" for b in board.beats) / n
        symbols = sum(b.kind in ("equation", "text") for b in board.beats) / n
        if live < MIN_LIVE:
            errors.append(f"only {live:.0%} of beats are `live`; aim for {MIN_LIVE:.0%} or more")
        if symbols > MAX_SYMBOLS:
            errors.append(f"{symbols:.0%} of beats are equations or text; keep it under {MAX_SYMBOLS:.0%}")
        if not any(b.ask for b in board.beats):
            errors.append("no beat has `ask = true`; let the viewer predict something before you show it")
        planned = sum(len(b.spoken.split()) for b in board.beats) / WORDS_PER_SECOND / 60
        if not 0.7 <= planned / board.minutes <= 1.2:
            warnings.append(f"narration is about {planned:.1f} min; the target is {board.minutes:g}")
        spoken = " ".join(b.spoken for b in board.beats)
        lengths = [len(s.split()) for s in re.split(r"(?<=[.?!])\s+", spoken) if s]
        if median(lengths) < MIN_SENTENCE:
            warnings.append(f"half the sentences have {median(lengths):g} words or fewer, which sounds choppy; "
                            "join related ones with so, but, because or which")
        run = []
        for b in board.beats + [None]:
            if b and b.kind in ("equation", "text"):
                run.append(b.id)
                continue
            if len(run) > 2:
                errors.append(f"{run[0]}..{run[-1]}: {len(run)} symbol-only beats in a row; put a picture between them")
            run = []
    return errors, warnings


def check_chapter(chapter, beats):
    """Catch syntax errors and storyboard mismatches in a second, before rendering."""
    path = chapter_file(chapter)
    if not path.exists():
        return [f"{path.relative_to(ROOT)} is missing (it needs `class Chapter(Narrated)`)"]
    try:
        tree = ast.parse(path.read_text())
    except SyntaxError as e:
        return [f"{path.name} line {e.lineno}: {e.msg}"]
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "beat" and n.args]
    if not all(isinstance(c.args[0], ast.Constant) for c in calls):
        return []  # ids are computed, so only rendering can tell
    used, planned = {c.args[0].value for c in calls}, {b.id for b in beats}
    return ([f"{path.name}: beat {u!r} is not in the storyboard" for u in sorted(used - planned)]
            + [f"{path.name}: beat {m!r} is never played" for m in sorted(planned - used)])

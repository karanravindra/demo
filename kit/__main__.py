"""uv run python -m kit <command>   (see `--help`)"""

import argparse
import json
import subprocess
import sys
import time

from . import project
from .project import BUILD, FINAL, ROOT

MAX_GAP = 3.0  # average seconds between one new motion and the next


def stop(title, lines):
    print(f"\n{title}", *lines, sep="\n  - ")
    raise SystemExit(1)


def storyboard(names=()):
    """Load and lint; optionally narrow to chapters named on the command line."""
    board = project.load()
    errors, warnings = project.lint(board)
    for w in warnings:
        print("warning:", w)
    if errors:
        stop("storyboard.toml needs fixing:", errors)
    unknown = set(names) - set(board.chapters)
    if unknown:
        stop("no such chapter:", sorted(unknown))
    return board, {c: b for c, b in board.chapters.items() if not names or c in names}


def cmd_start(args):
    from . import start

    # The skill pipes the user's words in, so they never need shell quoting.
    start.brief(" ".join(args.request) or ("" if sys.stdin.isatty() else sys.stdin.read()))


def cmd_api(_):
    from . import start

    print(start.api())


def cmd_warm(_):
    """Import the slow libraries once and make sure the voice model is here."""
    import faster_whisper  # noqa: F401
    import kokoro_onnx  # noqa: F401
    import manim  # noqa: F401
    import typst  # noqa: F401

    from . import voice

    voice.ensure_models()
    print("ready")


def cmd_lint(_):
    board, _ = storyboard()
    words = sum(len(b.spoken.split()) for b in board.beats)
    kinds = {k: sum(b.kind == k for b in board.beats) for k in project.KINDS}
    print(f"storyboard ok: {len(board.chapters)} chapters, {len(board.beats)} beats, "
          f"about {words / project.WORDS_PER_SECOND / 60:.1f} min; " + ", ".join(f"{v} {k}" for k, v in kinds.items()))
    from . import start

    start.background("voice")
    print("making the narration in the background; `draft` will use it and report any mispronunciation")


def _speech(beats):
    from . import voice

    try:
        bad = voice.listen(beats)
    except Exception as e:  # the speech-to-text model needs huggingface.co, which some networks block
        print(f"  NOT CHECKED: pronunciation, because the speech-to-text model is unavailable ({type(e).__name__})")
        return 0
    for score, b, heard in bad:
        print(f"  [{b.chapter}] {b.id}: sounds wrong ({score:.2f})\n      script: {b.spoken}\n      heard:  {heard}")
    return len(bad)


def cmd_voice(_):
    from . import voice

    board, _ = storyboard()
    print(f"{voice.synthesize(board.beats)} new clips", flush=True)
    if not _speech(board.beats) and (project.BUILD / "heard.json").exists():
        print("speech check ok: every clip was transcribed back correctly")


def _render(chapters, quality):
    from . import build, voice

    problems = [p for c, beats in chapters.items() for p in project.check_chapter(c, beats)]
    if problems:
        stop("fix before rendering:", problems)
    voice.synthesize([b for beats in chapters.values() for b in beats])
    changed, failures = build.render(chapters, quality)
    print(f"{quality}: rendered {len(changed)} of {len(chapters)} chapters ({len(chapters) - len(changed)} unchanged)")
    if failures:
        stop("render errors:", failures)
    return changed


def _check(chapters, quality):
    """Print layout and pacing problems; return how many there are."""
    from . import build

    notes = {c: build.marks(c, quality) for c in chapters}
    for c, m in notes.items():
        for line in m["problems"]:
            print(f"  [{c}] {line}")
    speech = _speech([b for beats in chapters.values() for b in beats])
    total = sum(m["length"] for m in notes.values())
    share = sum(m["still"] for m in notes.values()) / max(total, 1)
    pace = {c: build.pace(m) for c, m in notes.items()}
    slow = {c: p for c, p in pace.items() if p > MAX_GAP}
    for c, p in slow.items():
        print(f"  [{c}] something new moves only every {p:.1f}s; aim for about 2s, at most {MAX_GAP:g}s")
    count = sum(len(m["problems"]) for m in notes.values()) + speech + len(slow)
    words = sum(len(b.spoken.split()) for beats in chapters.values() for b in beats)
    print(f"{total / 60:.1f} min, {words / total * 60:.0f} words per minute, a new motion every "
          f"{sum(pace[c] * notes[c]['length'] for c in notes) / total:.1f}s, still frames {share:.0%}, {count} problems")
    return count


def cmd_draft(args):
    from . import build, review

    board, chapters = storyboard(args.chapters)
    changed = _render(chapters, "draft")
    _check(chapters, "draft")
    for c in changed:
        print("review:", review.sheet(c))
    if all(build.is_fresh(c, b, "draft") for c, b in board.chapters.items()):
        build.join(board.chapters, "draft", BUILD / "draft.mp4")
        print("preview:", (BUILD / "draft.mp4").relative_to(ROOT))
        print("whole video, one frame every 3s:", *review.strip(BUILD / "draft.mp4"))


def cmd_final(args):
    from . import build

    _, chapters = storyboard()
    _render(chapters, "draft")
    if _check(chapters, "draft") and not args.accept:
        stop("not delivered:", ["fix the problems above, or pass --accept if each one is deliberate"])
    _render(chapters, "final")
    out = FINAL / "video.mp4"
    length = build.join(chapters, "final", out)
    # passthrough: joined clips differ by under a millisecond, which rounding to 30 fps reports as an error
    probe = subprocess.run([build.FFMPEG, "-v", "error", "-i", str(out), "-fps_mode", "passthrough",
                            "-enc_time_base", "demux", "-f", "null", "-"],
                           capture_output=True, text=True)
    info = subprocess.run([build.FFMPEG, "-hide_banner", "-i", str(out)], capture_output=True, text=True).stderr
    if probe.returncode or probe.stderr.strip() or "1920x1080" not in info or "Audio: aac" not in info:
        stop("final file is damaged:", [probe.stderr[-500:] or info[-500:]])
    print(f"delivered {out.relative_to(ROOT)}: {int(length // 60)}:{int(length % 60):02}, 1080p30, "
          f"{out.stat().st_size / 1e6:.0f} MB, captions embedded and in video.srt")


def cmd_timings(_):
    log = BUILD / "timings.jsonl"
    rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
    totals = {}
    for r in rows:
        n, s = totals.get(r["command"], (0, 0))
        totals[r["command"]] = (n + 1, s + r["seconds"])
    for name, (n, s) in sorted(totals.items(), key=lambda x: -x[1][1]):
        print(f"{name:10} {n:3} runs {s:7.1f}s")


def main():
    parser = argparse.ArgumentParser(prog="kit", description="Paper to narrated video.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, text in {
        "start": "fetch a paper and print the briefing (the skill runs this for you)",
        "api": "print the building blocks for chapter files (the skill shows you this)",
        "lint": "check the storyboard, then start making its narration in the background",
        "voice": "make and speech-check the narration (lint starts this for you)",
        "draft": "render changed chapters at 480p, report problems, make review sheets",
        "final": "check, render at 1080p and deliver out/final/video.mp4",
        "warm": "load slow libraries and the voice model (start runs this for you)",
        "timings": "show how long each command has taken",
    }.items():
        p = sub.add_parser(name, help=text, description=text)
        if name == "start":
            p.add_argument("request", nargs="*", help="arXiv or PDF URL or a local PDF, plus a length such as '4 min'")
        if name == "draft":
            p.add_argument("chapters", nargs="*", help="only these chapters")
        if name == "final":
            p.add_argument("--accept", action="store_true", help="deliver despite reported problems")
    args = parser.parse_args()
    began, ok = time.time(), False
    try:
        globals()[f"cmd_{args.command}"](args)
        ok = True
    finally:
        if args.command not in ("timings", "api"):
            spent = time.time() - began
            BUILD.mkdir(parents=True, exist_ok=True)
            with (BUILD / "timings.jsonl").open("a") as f:
                f.write(json.dumps({"command": args.command, "seconds": round(spent, 1), "ok": ok}) + "\n")
            print(f"({args.command}: {spent:.0f}s)", file=sys.stderr)


if __name__ == "__main__":
    main()

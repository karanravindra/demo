"""uv run python -m kit <command>   (see `--help`)"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.request

from . import project
from .project import BUILD, FINAL, ROOT

MAX_STILL = 0.30  # share of the video that may be a held frame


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


def cmd_setup(_):
    problems = [f"{tool} is missing" for tool in ("pkg-config",) if not shutil.which(tool)]
    try:
        import manim  # noqa: F401
        import typst  # noqa: F401
    except ImportError as e:
        problems.append(f"{e} (needs `brew install cairo pango pkgconf`)")
    if problems:
        stop("setup problems:", problems)
    from . import voice

    voice.ensure_models()
    print("ready: manim, typst, ffmpeg and the Kokoro voice are all available")


def cmd_paper(args):
    import pymupdf

    out = BUILD / "paper"
    out.mkdir(parents=True, exist_ok=True)
    pdf = out / "paper.pdf"
    if re.match(r"https?://", args.source):
        url = re.sub(r"arxiv\.org/abs/", "arxiv.org/pdf/", args.source)
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        pdf.write_bytes(urllib.request.urlopen(request, timeout=60).read())
    else:
        shutil.copy(args.source, pdf)
    doc = pymupdf.open(pdf)
    text = "\n".join(f"=== PAGE {i} ===\n{page.get_text()}" for i, page in enumerate(doc, 1))
    (out / "paper.txt").write_text(text)
    for i, page in enumerate(doc, 1):
        page.get_pixmap(dpi=110).save(out / f"page-{i:02}.png")
    print(f"{doc.page_count} pages, {len(text.split())} words\n"
          f"text:  {(out / 'paper.txt').relative_to(ROOT)}\npages: {out.relative_to(ROOT)}/page-NN.png (for figures)")


def cmd_lint(_):
    board, _ = storyboard()
    words = sum(len(b.spoken.split()) for b in board.beats)
    kinds = {k: sum(b.kind == k for b in board.beats) for k in project.KINDS}
    print(f"storyboard ok: {len(board.chapters)} chapters, {len(board.beats)} beats, "
          f"about {words / project.WORDS_PER_SECOND / 60:.1f} min; " + ", ".join(f"{v} {k}" for k, v in kinds.items()))


def cmd_voice(_):
    from . import voice

    board, _ = storyboard()
    new = voice.synthesize(board.beats)
    print(f"{new} new clips, {sum(map(voice.seconds, board.beats)) / 60:.1f} min of narration", flush=True)
    bad = voice.listen(board.beats)
    for score, b, heard in bad:
        print(f"sounds wrong ({score:.2f}) {b.id}\n    script: {b.spoken}\n    heard:  {heard}")
    if not bad:
        print("speech check ok: every clip was transcribed back correctly")


def _render(chapters, quality):
    from . import build, voice

    missing = [f"{project.chapter_file(c).relative_to(ROOT)} (needs `class Chapter(Narrated)`)"
               for c in chapters if not project.chapter_file(c).exists()]
    if missing:
        stop("chapter files missing:", missing)
    voice.synthesize([b for beats in chapters.values() for b in beats])
    changed, failures = build.render(chapters, quality)
    print(f"rendered {len(changed)} of {len(chapters)} chapters ({len(chapters) - len(changed)} unchanged)")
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
    total = sum(m["length"] for m in notes.values())
    share = sum(m["still"] for m in notes.values()) / max(total, 1)
    count = sum(len(m["problems"]) for m in notes.values())
    print(f"{total / 60:.1f} min, still frames {share:.0%} (limit {MAX_STILL:.0%}), {count} problems")
    return count + (share > MAX_STILL)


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


def cmd_final(args):
    from . import build

    _, chapters = storyboard()
    _render(chapters, "draft")
    if _check(chapters, "draft") and not args.accept:
        stop("not delivered:", ["fix the problems above, or pass --accept if each one is deliberate"])
    _render(chapters, "final")
    out = FINAL / "video.mp4"
    length = build.join(chapters, "final", out)
    probe = subprocess.run([build.FFMPEG, "-v", "error", "-i", str(out), "-f", "null", "-"],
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
        "setup": "check tools and fetch the voice model (once per machine)",
        "paper": "download a paper and extract its text and page images",
        "lint": "check the storyboard for pace, variety and missing sources",
        "voice": "synthesize narration and check it by speech recognition; run in the background",
        "draft": "render changed chapters at 480p, report problems, make review sheets",
        "final": "check, render at 1080p and deliver out/final/video.mp4",
        "timings": "show how long each command has taken",
    }.items():
        p = sub.add_parser(name, help=text, description=text)
        if name == "paper":
            p.add_argument("source", help="arXiv or PDF URL, or a local PDF")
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
        if args.command != "timings":
            spent = time.time() - began
            BUILD.mkdir(parents=True, exist_ok=True)
            with (BUILD / "timings.jsonl").open("a") as f:
                f.write(json.dumps({"command": args.command, "seconds": round(spent, 1), "ok": ok}) + "\n")
            print(f"({args.command}: {spent:.0f}s)", file=sys.stderr)


if __name__ == "__main__":
    main()

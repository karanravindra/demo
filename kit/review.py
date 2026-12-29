"""Contact sheets: beat by beat for a chapter, or evenly through a whole video."""

import subprocess
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw

from .build import FFMPEG, marks, video, workers
from .project import BUILD, ROOT

W, H, BAR, COLUMNS = 480, 270, 20, 4


def _grab(job):
    path, t, png = job
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1",
                    "-vf", f"scale={W}:{H}", str(png)], check=True)


def sheet(chapter, quality="draft"):
    out = BUILD / "review"
    (out / "frames").mkdir(parents=True, exist_ok=True)
    jobs, labels = [], []
    for m in marks(chapter, quality)["beats"]:
        for name, t in (("mid", (m["start"] + m["end"]) / 2), ("end", m["end"] - 0.15)):
            jobs.append((video(chapter, quality), t, out / "frames" / f"{chapter}-{m['id']}-{name}.png"))
            labels.append(f"{m['id']}  {name}  {t:.1f}s")
    with ThreadPoolExecutor(workers()) as pool:
        list(pool.map(_grab, jobs))
    rows = -(-len(jobs) // COLUMNS)
    page = Image.new("RGB", (COLUMNS * W, rows * (H + BAR)), "#3a3a3a")
    for i, ((_, _, png), label) in enumerate(zip(jobs, labels)):
        x, y = i % COLUMNS * W, i // COLUMNS * (H + BAR)
        page.paste(Image.open(png).convert("RGB"), (x + 1, y + BAR))
        ImageDraw.Draw(page).text((x + 6, y + 4), label, fill="#ffff66")
    path = out / f"{chapter}.png"
    page.save(path)
    return path.relative_to(ROOT)


def strip(path, every=3):
    """Frames at regular intervals, to catch what happens between the beat snapshots."""
    out = BUILD / "review"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("watch-*.png"):
        old.unlink()
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(path), "-vf",
                    f"fps=1/{every},scale={W}:{H},tile=4x8:padding=3:color=0x3a3a3a", "-fps_mode", "vfr",
                    str(out / "watch-%d.png")], check=True)
    return [p.relative_to(ROOT) for p in sorted(out.glob("watch-*.png"))]

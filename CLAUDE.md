# Paper to video

This repo turns a research paper into a short, visual, narrated explainer.
**The deliverable is always `out/final/video.mp4`.** To make one, invoke the `generate-video` skill with the paper's
URL and any length or focus as its arguments. It fetches the paper and prepares everything before you start.

- Your work goes in `video/`: `storyboard.toml`, and one file per chapter in `video/chapters/`.
- `kit/` is shared tooling: rendering, Kokoro narration, captions, layout checks, house style. Use it as is.
  If it has a bug, make the smallest fix and mention it in your report.
- `.claude/skills/generate-video/style.md` is the target style, with the videos it was learned from.
- `examples/demo/` is a tiny finished project to copy patterns from.
- `build/` is scratch and ignored by git.
- Run commands from the repo root: `uv run python -m kit --help`.
- Narration is Kokoro only. No LaTeX: equations are Typst.

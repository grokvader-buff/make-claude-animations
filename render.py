#!/usr/bin/env python3
"""Render a project file to MP4.

  python render.py project.py --check                 validate shot list
  python render.py project.py --stills 0.5,6,12.9     PNG frames to look at
  python render.py project.py --draft -o draft.mp4    quick half-size preview
  python render.py project.py -o final.mp4            1280x720 master
  python render.py project.py -o final.mp4 --only s3  redraw one shot

A project defines SHOTS = [(shot_id, seconds, draw_fn), ...] and optionally
FPS (30), DURATION (13.0). draw_fn(t, dur) returns a stage-sized image.
"""
import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine  # noqa: E402


def load(path):
    spec = importlib.util.spec_from_file_location("project", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(p):
    fps, target = getattr(p, "FPS", 30), getattr(p, "DURATION", 13.0)
    ids = [s[0] for s in p.SHOTS]
    if len(ids) != len(set(ids)):
        sys.exit("error: shot ids must be unique")
    frames = [round(d * fps) for _, d, _ in p.SHOTS]
    if min(frames) < 1:
        sys.exit("error: every shot needs at least one frame")
    if sum(frames) != round(target * fps):
        sys.exit(f"error: shots total {sum(frames)} frames ({sum(frames) / fps:.3f}s), "
                 f"need {round(target * fps)} ({target}s)")
    return fps, frames


def frame(draw, t, dur, size):
    img = draw(t, dur).convert("RGB")
    return img.resize(size, engine.Image.LANCZOS) if img.size != size else img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("-o", "--out", default="out.mp4")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--stills", help="comma-separated times in seconds")
    ap.add_argument("--only", help="comma-separated shot ids to redraw")
    a = ap.parse_args()

    if a.draft:
        engine.SS = 1
    p = load(a.project)
    fps, frames = check(p)
    size = (640, 360) if a.draft else (engine.W, engine.H)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    if a.check:
        start = 0
        for (sid, _, _), n in zip(p.SHOTS, frames):
            print(f"{sid:12s} {start / fps:6.2f}s -> {(start + n) / fps:6.2f}s  {n} frames")
            start += n
        print(f"OK: {sum(frames) / fps:.2f}s at {fps} fps")
        return

    if a.stills:
        for ts in a.stills.split(","):
            n, start = min(int(float(ts) * fps), sum(frames) - 1), 0
            for (sid, _, draw), count in zip(p.SHOTS, frames):
                if n < start + count:
                    path = out.parent / f"still_{float(ts):05.2f}_{sid}.png"
                    frame(draw, (n - start) / fps, count / fps, size).save(path)
                    print(path)
                    break
                start += count
        return

    cache = out.parent / f".shots_{out.stem}{'_draft' if a.draft else ''}"
    cache.mkdir(exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    if only and only - {s[0] for s in p.SHOTS}:
        sys.exit(f"error: unknown shot id(s): {only - {s[0] for s in p.SHOTS}}")
    files = []
    for (sid, _, draw), count in zip(p.SHOTS, frames):
        part = cache / f"{sid}.mp4"
        files.append(part)
        if only and sid not in only and part.exists():
            continue
        tmp = cache / f"{sid}.tmp.mp4"
        proc = engine.ffmpeg_writer(tmp, fps, *size)
        for i in range(count):
            proc.stdin.write(frame(draw, i / fps, count / fps, size).tobytes())
        proc.stdin.close()
        if proc.wait():
            sys.exit(f"ffmpeg failed on shot {sid}")
        tmp.replace(part)
        print(f"rendered {sid} ({count} frames)", flush=True)

    listing = cache / "list.txt"
    listing.write_text("".join(f"file '{f.name}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(listing), "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

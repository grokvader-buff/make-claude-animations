#!/usr/bin/env python3
"""Edit videos with ffmpeg. Inputs are never overwritten.

  info IN
  trim IN OUT --start 2 --end 8
  cut IN OUT --remove 4.0-5.5
  speed IN OUT --factor 1.25
  fit IN OUT --seconds 13          retime to an exact length
  join OUT A B C                   concatenate (normalises size and fps)
  caption IN OUT --srt subs.srt    burn in subtitles
  title IN OUT --text "..." --start 0 --end 2
  audio IN OUT --track music.wav   add or replace sound
  grade IN OUT --look warm|cool|noir|vivid
  vertical IN OUT                  9:16 with blurred fill
  gif IN OUT
  sheet IN OUT                     contact sheet for review
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]


def run(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,width,height,r_frame_rate:format=duration",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    num, den = v["r_frame_rate"].split("/")
    return {"duration": float(d["format"]["duration"]), "width": v["width"], "height": v["height"],
            "fps": int(num) / int(den), "audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def atempo(f):
    parts = []
    while f > 2:
        parts.append("atempo=2.0")
        f /= 2
    while f < .5:
        parts.append("atempo=0.5")
        f /= .5
    return ",".join(parts + [f"atempo={f:.6f}"])


def retime(src, dst, factor, seconds=None):
    info = probe(src)
    args = ["-i", src, "-vf", f"setpts=PTS/{factor},fps={info['fps']}"]
    if info["audio"]:
        args += ["-af", atempo(factor)]
    if seconds:
        args += ["-t", seconds]
    run(args + ENC + [dst])


def keep(src, dst, ranges):
    """Keep the given (start, end) ranges, in order, frame-accurately."""
    info = probe(src)
    ranges = [(a, b) for a, b in ranges if b - a > .01]
    if not ranges:
        sys.exit("error: nothing left to keep")
    f, pads = [], ""
    for i, (a, b) in enumerate(ranges):
        f.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
        pads += f"[v{i}]"
        if info["audio"]:
            f.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}]")
            pads += f"[a{i}]"
    na = 1 if info["audio"] else 0
    f.append(f"{pads}concat=n={len(ranges)}:v=1:a={na}[v]" + ("[a]" if na else ""))
    maps = ["-map", "[v]"] + (["-map", "[a]"] if na else [])
    run(["-i", src, "-filter_complex", ";".join(f), *maps, *ENC, dst])


def join(dst, sources):
    first = probe(sources[0])
    w, h, fps = first["width"], first["height"], first["fps"]
    args, f, pads = [], [], ""
    for s in sources:
        args += ["-i", s]
    for i, s in enumerate(sources):
        info = probe(s)
        f.append(f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
                 f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,fps={fps},setsar=1[v{i}]")
        if info["audio"]:
            f.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,"
                     f"apad,atrim=0:{info['duration']}[a{i}]")
        else:
            f.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{info['duration']}[a{i}]")
        pads += f"[v{i}][a{i}]"
    f.append(f"{pads}concat=n={len(sources)}:v=1:a=1[v][a]")
    run([*args, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]", *ENC, dst])


def with_tempfile_filter(src, dst, name, content, make_filter):
    """Run a filter that reads a text file, from a temp dir to avoid path escaping."""
    with tempfile.TemporaryDirectory() as d:
        Path(d, name).write_text(content, encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(Path(src).resolve()),
                        "-vf", make_filter(name), *ENC, str(Path(dst).resolve())], check=True, cwd=d)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name, io=True):
        p = sub.add_parser(name)
        if io:
            p.add_argument("src")
            p.add_argument("dst")
        return p

    sub.add_parser("info").add_argument("src")
    p = cmd("trim"); p.add_argument("--start", type=float, default=0); p.add_argument("--end", type=float)
    cmd("cut").add_argument("--remove", required=True, help="start-end seconds")
    cmd("speed").add_argument("--factor", type=float, required=True)
    cmd("fit").add_argument("--seconds", type=float, default=13.0)
    p = sub.add_parser("join"); p.add_argument("dst"); p.add_argument("sources", nargs="+")
    cmd("caption").add_argument("--srt", required=True)
    p = cmd("title"); p.add_argument("--text", required=True)
    p.add_argument("--start", type=float, default=0); p.add_argument("--end", type=float, default=2)
    cmd("audio").add_argument("--track", required=True)
    cmd("grade").add_argument("--look", choices=["warm", "cool", "noir", "vivid"], required=True)
    cmd("vertical"); cmd("gif"); cmd("sheet")
    a = ap.parse_args()

    if a.cmd == "info":
        print(json.dumps(probe(a.src), indent=2))
        return
    inputs = a.sources if a.cmd == "join" else [a.src]
    if any(Path(a.dst).resolve() == Path(s).resolve() for s in inputs):
        sys.exit("error: output must differ from input")
    Path(a.dst).parent.mkdir(parents=True, exist_ok=True)

    if a.cmd == "join":
        join(a.dst, a.sources)
    elif a.cmd == "trim":
        keep(a.src, a.dst, [(a.start, a.end if a.end is not None else probe(a.src)["duration"])])
    elif a.cmd == "cut":
        x, y = map(float, a.remove.split("-"))
        keep(a.src, a.dst, [(0, x), (y, probe(a.src)["duration"])])
    elif a.cmd == "speed":
        if a.factor <= 0:
            sys.exit("error: factor must be positive")
        retime(a.src, a.dst, a.factor)
    elif a.cmd == "fit":
        retime(a.src, a.dst, probe(a.src)["duration"] / a.seconds, a.seconds)
    elif a.cmd == "caption":
        with_tempfile_filter(a.src, a.dst, "s.srt", Path(a.srt).read_text(encoding="utf-8-sig"),
                             lambda n: f"subtitles={n}")
    elif a.cmd == "title":
        with_tempfile_filter(
            a.src, a.dst, "t.txt", a.text,
            lambda n: (f"drawtext=textfile={n}:expansion=none:fontsize=h/11:fontcolor=white:"
                       f"borderw=4:bordercolor=black:x=(w-tw)/2:y=h*0.78:"
                       f"enable='between(t,{a.start},{a.end})'"))
    elif a.cmd == "audio":
        d = probe(a.src)["duration"]
        run(["-i", a.src, "-i", a.track, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
             "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-t", d, "-movflags", "+faststart", a.dst])
    elif a.cmd == "grade":
        looks = {"warm": "colorbalance=rm=.08:bm=-.08", "cool": "colorbalance=rm=-.07:bm=.09",
                 "noir": "hue=s=0,eq=contrast=1.25", "vivid": "eq=saturation=1.3:contrast=1.08"}
        run(["-i", a.src, "-vf", looks[a.look], *ENC, a.dst])
    elif a.cmd == "vertical":
        f = ("[0:v]split[a][b];[a]scale=720:1280:force_original_aspect_ratio=increase,"
             "crop=720:1280,boxblur=24[bg];[b]scale=720:-2[fg];[bg][fg]overlay=0:(H-h)/2")
        run(["-i", a.src, "-filter_complex", f, *ENC, a.dst])
    elif a.cmd == "gif":
        run(["-i", a.src, "-filter_complex",
             "fps=12,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse", a.dst])
    elif a.cmd == "sheet":
        d = probe(a.src)["duration"]
        run(["-i", a.src, "-vf", f"fps=12/{d},scale=426:-2,tile=3x4", "-frames:v", "1", a.dst])
    print(f"wrote {a.dst}")


if __name__ == "__main__":
    if not shutil.which("ffmpeg"):
        sys.exit("error: ffmpeg is not installed")
    main()

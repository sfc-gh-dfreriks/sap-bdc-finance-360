#!/usr/bin/env python3
"""Cut long silences out of a finished walkthrough MP4, keeping picture and voice in sync.

    python3 trim_silence.py IN.mp4 OUT.mp4 [--min 1.2] [--keep 0.45] [--db -40]

Silences longer than --min seconds (ffmpeg silencedetect at --db) are shortened to --keep seconds; video and audio are cut
at the same points. The opening title and closing card are left as they are (first and last 6 s).
"""
import argparse
import re
import subprocess

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--min", type=float, default=1.2)
ap.add_argument("--keep", type=float, default=0.45)
ap.add_argument("--db", type=float, default=-40)
a = ap.parse_args()

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src],
                           capture_output=True, text=True).stdout)
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.src, "-af", f"silencedetect=noise={a.db}dB:d={a.min}", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
cuts = [(s + a.keep / 2, e - a.keep / 2) for s, e in zip(starts, ends) if s > 6 and e < dur - 6 and e - s > a.min]
keep, t = [], 0.0
for s, e in cuts:
    keep.append((t, s)); t = e
keep.append((t, dur))
sel = "+".join(f"between(t,{s:.3f},{e:.3f})" for s, e in keep)
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", a.src,
                "-vf", f"select='{sel}',setpts=N/FRAME_RATE/TB", "-af", f"aselect='{sel}',asetpts=N/SR/TB",
                "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", a.dst],
               check=True)
out = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.dst],
                           capture_output=True, text=True).stdout)
print(f"{len(cuts)} silences cut · {dur:.1f}s -> {out:.1f}s")

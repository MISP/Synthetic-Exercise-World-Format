#!/usr/bin/env python3
"""Render one seamless rotation of Nacre from its unlabelled 2:1 painting."""

import argparse
import math
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image


MAP = Path(__file__).resolve().parents[1] / "images/planet_nacre.png"


def load_map(path):
    with Image.open(path) as image:
        if image.width != 2 * image.height:
            raise ValueError("Expected a 2:1 longitude/latitude map")
        texture = np.array(image.convert("RGB"), dtype=np.float32)

    # The painted ocean edges differ slightly. Feather the join in place,
    # keeping every column at its original longitude.
    width = max(1, texture.shape[1] // 100)
    west = texture[:, :width]
    east = texture[:, :-width - 1:-1]
    weight = np.linspace(0.5, 0, width, dtype=np.float32)[None, :, None]
    difference = (east - west) * weight
    west += difference
    east -= difference
    return texture


def project(x, y, tilt):
    """Inverse orthographic projection. Screen y points up, z faces the viewer."""
    angle = math.radians(tilt)
    east = x * math.cos(angle) - y * math.sin(angle)
    north = x * math.sin(angle) + y * math.cos(angle)
    z = np.sqrt(np.maximum(0, 1 - x * x - y * y))
    u = 0.5 + np.arctan2(east, z) / (2 * np.pi)
    v = 0.5 - np.arcsin(np.clip(north, -1, 1)) / np.pi
    return u, v, z


def renderer(texture, size, tilt):
    """Precompute the camera and lighting. Only longitude changes per frame."""
    height, width, _ = texture.shape
    radius = size * 0.421875
    axis = (np.arange(size, dtype=np.float32) + 0.5 - size / 2) / radius
    x, y = np.meshgrid(axis, -axis)
    r = np.hypot(x, y)
    disc = r <= 1
    # Fixed, seeded star field and a thin sunlit atmospheric halo.
    sky = np.zeros((size, size, 3), dtype=np.float32)
    sky[:] = [2, 5, 13]
    rng = np.random.default_rng(42)
    stars = rng.random(r.shape) < 0.0016
    sky[stars] += rng.uniform(22, 185, (stars.sum(), 1)) * [0.83, 0.91, 1]
    light = np.clip(0.50 - 0.43 * x + 0.31 * y, 0.04, 1)
    distance = np.maximum(0, r - 1)
    glow = 0.82 * np.exp(-distance * 125) + 0.18 * np.exp(-distance * 14)
    sky += (light * glow)[..., None] * np.array([63, 168, 255], np.float32)

    x, y = x[disc], y[disc]
    u, v, z = project(x, y, tilt)
    sun = np.clip(-0.49 * x + 0.34 * y + 0.803 * z, 0, 1)
    diffuse = (0.13 + 1.04 * np.sqrt(sun))[:, None]
    rim = ((1 - z)**3 * light[disc])[:, None]
    haze = rim * np.array([83, 172, 245], np.float32)
    # Fade into the atmosphere at the limb, where many texels share a pixel.
    edge = np.clip((1 - r[disc]) * radius, 0, 1)[:, None]
    haze = edge * haze + (1 - edge) * sky[disc]
    diffuse *= edge * (1 - 0.5 * rim)
    background = np.clip(sky, 0, 255).astype(np.uint8)

    # Bilinear sampling with periodic longitude and clamped latitude.
    # A second copy makes the seam continuous even at fractional offsets.
    pixels = np.tile(texture, (1, 2, 1))
    row = np.clip(v * height - 0.5, 0, height - 1)
    top = row.astype(np.int32)
    bottom = np.minimum(top + 1, height - 1)
    fy = (row - top).astype(np.float32)[:, None]
    column = u * width - 0.5

    def render(turn):
        col = column + (turn % 1) * width
        left = col.astype(np.int32)
        fx = (col - left).astype(np.float32)[:, None]
        upper = pixels[top, left] * (1 - fx) + pixels[top, left + 1] * fx
        lower = pixels[bottom, left] * (1 - fx) + pixels[bottom, left + 1] * fx
        color = upper + (lower - upper) * fy
        frame = background.copy()
        frame[disc] = np.clip(color * diffuse + haze, 0, 255)
        return frame

    return render


def encode(render, path, size, fps, seconds):
    command = [
        "ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{size}x{size}", "-framerate", str(fps), "-i", "pipe:0",
    ]
    if path.suffix.lower() == ".gif":
        command += [
            "-filter_complex", "split[a][b];[a]palettegen=stats_mode=single[p];"
                               "[b][p]paletteuse=new=1:dither=bayer",
            "-loop", "0",
        ]
    else:
        command += ["-vf", "setsar=1", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    "-movflags", "+faststart", "-metadata", "title=Planet Nacre",
                    "-metadata", "artist=MISP Synthetic Exercise World contributors (CC BY 4.0)"]
    # Leave any previous animation intact if rendering or encoding fails.
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as temp:
        output = Path(temp) / path.name
        count = fps * seconds
        with subprocess.Popen([*command, str(output)], stdin=subprocess.PIPE) as process:
            with process.stdin as stream:
                # The next frame after the last is frame zero. Do not duplicate it.
                for i in range(count):
                    stream.write(render(i / count).tobytes())
            if process.wait():
                raise SystemExit("FFmpeg could not encode the animation")
        output.replace(path)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--output", type=Path, default=Path("nacre.mp4"), help="MP4 or GIF path")
    parser.add_argument("--size", type=int, default=768, help="even frame width and height in pixels")
    parser.add_argument("--seconds", type=int, default=16, help="duration of one turn")
    parser.add_argument("--fps", type=int, default=24, help="frames per second")
    parser.add_argument("--tilt", type=float, default=10, help="clockwise tilt of north in degrees")
    args = parser.parse_args()
    if args.output.suffix.lower() not in {".mp4", ".gif"}:
        parser.error("--output must end in .mp4 or .gif")
    if args.size < 64 or args.size % 2:
        parser.error("--size must be even and at least 64")
    if args.seconds <= 0 or args.fps <= 0 or args.fps * args.seconds < 2:
        parser.error("use positive --seconds and --fps for at least two frames")
    if not math.isfinite(args.tilt):
        parser.error("--tilt must be finite")
    if not shutil.which("ffmpeg"):
        parser.error("install FFmpeg and add it to PATH")
    render = renderer(load_map(MAP), args.size, args.tilt)
    encode(render, args.output, args.size, args.fps, args.seconds)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()

from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common.viz import (PALETTE, card_figure, caption, save_animation,
                        use_headless_if_saving)

# ---- tunables -------------------------------------------------------------
AXIOM = "X"
RULES = {"X": "F+[[X]-X]-F[-FX]+X", "F": "FF"}   # the classic fractal plant
ITERATIONS = 5         # how many times the grammar rewrites itself
ANGLE = 24.0           # degrees turned at + and -
SEG_PER_FRAME = 16     # stem segments drawn per frame (the growth speed)
BLOOM_FRAMES = 26      # frames over which the flowers open
HOLD_FRAMES = 26       # frames to hold the full plant before looping


def expand(axiom, rules, n):
    """Rewrite the axiom n times. One tiny rule, applied over and over, is
    the whole trick: the plant's complexity is just recursion made visible."""
    s = axiom
    for _ in range(n):
        s = "".join(rules.get(ch, ch) for ch in s)
    return s


def interpret(s, angle_deg):
    """Turtle-walk the string into line segments and flower tips.

    F = draw forward, + / - = turn, [ = remember spot, ] = jump back to it.
    Every time a branch ends ( ] ) we drop a flower bud at its tip.
    """
    angle = math.radians(angle_deg)
    x, y, a = 0.0, 0.0, math.pi / 2     # start at origin, pointing up
    depth = 0
    stack = []
    segments, depths, tips = [], [], []
    step = 1.0
    for ch in s:
        if ch == "F":
            nx = x + step * math.cos(a)
            ny = y + step * math.sin(a)
            segments.append(((x, y), (nx, ny)))
            depths.append(depth)
            x, y = nx, ny
        elif ch == "+":
            a -= angle
        elif ch == "-":
            a += angle
        elif ch == "[":
            stack.append((x, y, a, depth))
            depth += 1
        elif ch == "]":
            tips.append((x, y))
            x, y, a, depth = stack.pop()
    tips.append((x, y))
    return segments, np.array(depths), tips


def lerp(c0, c1, t):
    return c0 * (1 - t) + c1 * t


def hex_to_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", metavar="OUT.mp4")
    args = ap.parse_args()
    use_headless_if_saving(args.save)

    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation
    from matplotlib.collections import LineCollection

    s = expand(AXIOM, RULES, ITERATIONS)
    segments, depths, tips = interpret(s, ANGLE)
    segments = np.array(segments)          # (M, 2, 2)
    tips = np.array(tips)

    # normalize the whole plant into a centered, square card with a margin
    pts = segments.reshape(-1, 2)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    span = (hi - lo).max()
    center = (hi + lo) / 2

    def norm(p):
        return (p - center) / span * 0.9 + 0.5

    segments = norm(segments)
    tips = norm(tips)

    # stems: cool violet at the base, brightening to cyan toward the tips
    base = hex_to_rgb(PALETTE["cool"])
    tipc = hex_to_rgb(PALETTE["cyan"])
    dmax = depths.max() or 1
    seg_colors = np.array([lerp(base, tipc, d / dmax) for d in depths])

    pink = hex_to_rgb(PALETTE["pink"])
    hot = hex_to_rgb(PALETTE["hot"])

    n_seg = len(segments)
    grow_frames = (n_seg + SEG_PER_FRAME - 1) // SEG_PER_FRAME
    total = grow_frames + BLOOM_FRAMES + HOLD_FRAMES

    fig, ax = card_figure()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    lc = LineCollection([], linewidths=1.4, capstyle="round")
    ax.add_collection(lc)
    # blossoms start invisible and scale up during the bloom
    blossoms = ax.scatter(tips[:, 0], tips[:, 1], s=0, marker="*",
                          color=pink, edgecolors="none", zorder=3, alpha=0.9)
    caption(ax, "L-system · a flower grown from one rule")

    def render(frame):
        shown = min(frame * SEG_PER_FRAME, n_seg)
        lc.set_segments(segments[:shown])
        lc.set_color(seg_colors[:shown])
        if frame >= grow_frames:
            t = min((frame - grow_frames + 1) / BLOOM_FRAMES, 1.0)
            sizes = np.full(len(tips), 26.0 * t)
            blossoms.set_sizes(sizes)
            blossoms.set_color(lerp(pink, hot, t))
        return (lc, blossoms)

    anim = FuncAnimation(fig, render, frames=total, interval=45, blit=False)

    if args.save:
        save_animation(anim, args.save, fps=22)
    else:
        plt.show()


if __name__ == "__main__":
    main()

"""Paired synthetic 3D point-based rigid registration experiment."""
import argparse
import csv
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SIGMA = 1.0  # mm per axis in each frame
LAYOUTS = {"spread": 40.0, "clustered": 10.0}  # box half-width in mm
TARGETS = {"near": np.array([5., 0., 0.]), "remote": np.array([100., 0., 0.])}
CORNERS = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
ANGLE = np.deg2rad(30.)
ROT = np.array([[np.cos(ANGLE), -np.sin(ANGLE), 0.],
                [np.sin(ANGLE), np.cos(ANGLE), 0.], [0., 0., 1.]])
SHIFT = np.array([24., -12., 8.])


def rigid_fit(source, destination):
    """Return R,t for row-wise points mapped by X @ R.T + t."""
    x, y = (np.asarray(a, dtype=float) for a in (source, destination))
    if x.ndim != 2 or x.shape[1:] != (3,) or x.shape != y.shape or len(x) < 3:
        raise ValueError("Expected matched N-by-3 arrays with N >= 3")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Coordinates must be finite")
    xc, yc = x - x.mean(axis=0), y - y.mean(axis=0)
    cov = xc.T @ yc
    if np.linalg.matrix_rank(cov) < 2:
        raise ValueError("Correspondences do not constrain a unique rotation")
    u, _, vt = np.linalg.svd(cov)
    correction = np.diag([1., 1., np.linalg.det(vt.T @ u.T)])
    r = vt.T @ correction @ u.T
    return r, y.mean(axis=0) - x.mean(axis=0) @ r.T


def simulate(trials, seed):
    rng = np.random.default_rng(seed)
    rows = []
    for trial in range(trials):
        source_noise, dest_noise = rng.normal(0, SIGMA, (2, len(CORNERS), 3))
        for layout, radius in LAYOUTS.items():
            true_x = radius * CORNERS
            x = true_x + source_noise
            y = true_x @ ROT.T + SHIFT + dest_noise
            r, t = rigid_fit(x, y)
            residuals = x @ r.T + t - y
            row = dict(trial=trial, layout=layout,
                       fre_mm=np.sqrt(np.mean(np.sum(residuals**2, axis=1))))
            for label, target in TARGETS.items():
                error = target @ r.T + t - (target @ ROT.T + SHIFT)
                row[f"tre_{label}_mm"] = np.linalg.norm(error)
            rows.append(row)
    return rows


def write_table(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


METRICS = ("fre_mm", "tre_near_mm", "tre_remote_mm")


def summarize(rows):
    summaries = []
    differences = []
    for metric in METRICS:
        values = {layout: np.array([row[metric] for row in rows if row["layout"] == layout])
                  for layout in LAYOUTS}
        for layout, v in values.items():
            summaries.append(dict(layout=layout, metric=metric, mean_mm=v.mean(),
                                  rms_mm=np.sqrt(np.mean(v**2)), p95_mm=np.quantile(v, .95)))
        delta = values["clustered"] - values["spread"]
        se = delta.std(ddof=1) / np.sqrt(len(delta))
        differences.append(dict(metric=metric, mean_difference_mm=delta.mean(),
                                mc_se_mm=se, mc_low95_mm=delta.mean()-1.96*se,
                                mc_high95_mm=delta.mean()+1.96*se))
    return summaries, differences


def plot(summaries, path):
    image = Image.new("RGB", (1480, 650), "#ffffff")
    draw = ImageDraw.Draw(image)
    ink, muted, grid = "#172c3b", "#405565", "#d7dfe3"
    colors = {"spread": "#137773", "clustered": "#b45726"}
    fonts = {k: ImageFont.load_default(size=k) for k in (18, 20, 22, 27, 36)}

    def label(x, y, value, size=20, color=ink, anchor="lt"):
        draw.text((x, y), value, font=fonts[size], fill=color, anchor=anchor)

    label(42, 30, "Fiducial spacing and target error in rigid registration", 36)
    draw.line((42, 87, 1430, 87), fill=grid, width=2)
    label(42, 114, "A   Fiducials and held-out targets", 27)
    label(42, 157, "Source frame, viewed along the z axis", 20, muted)
    label(760, 114, "B   Mean registration error", 27)
    label(760, 157, "Paired layouts with identical localization noise", 20, muted)

    # Orthographic projection uses the same physical scale on both axes.
    ox, oy, px = 254, 374, 3.7
    draw.line((64, oy, 666, oy), fill=grid, width=2)
    draw.line((ox, 202, ox, 545), fill=grid, width=2)
    label(665, oy+18, "x", 20, muted)
    label(ox+10, 202, "y", 20, muted)
    for layout, half_width in LAYOUTS.items():
        radius = px * half_width
        color = colors[layout]
        draw.rectangle((ox-radius, oy-radius, ox+radius, oy+radius), outline=color, width=2)
        for i in (-1, 1):
            for j in (-1, 1):
                x, y = ox + i*radius, oy + j*radius
                draw.ellipse((x-6, y-6, x+6, y+6), fill=color)
    for name, target in TARGETS.items():
        x = ox + px * target[0]
        draw.polygon([(x, oy-7), (x+7, oy), (x, oy+7), (x-7, oy)], fill=ink)
        label(x+8, oy+48, f"{name.capitalize()}  {target[0]:.0f} mm", 18)
        draw.line((x, oy+9, x+8, oy+43), fill=ink)
    draw.line((64, 561, 64+px*20, 561), fill=ink, width=3)
    label(150, 551, "20 mm", 18)
    label(42, 604, "Each corner dot shows two fiducials at opposite z depths.", 18, muted)

    chart_x, chart_w = 970, 380
    axis_max = max(1, math.ceil(max(row["mean_mm"] for row in summaries)))
    for i in range(6):
        x = chart_x + chart_w*i/5
        draw.line((x, 243, x, 526), fill=grid)
        label(x, 535, f"{axis_max*i/5:g}", 18, muted, "mt")
    label(chart_x+chart_w/2, 572, "Mean error (mm)", 20, ink, "mt")
    for i, (layout, color) in enumerate(colors.items()):
        x = 760+i*210
        draw.rectangle((x, 206, x+22, 220), fill=color)
        label(x+32, 201, layout.capitalize(), 20)
    names = ("Fiducial fit (FRE)", "Near target (TRE)", "Remote target (TRE)")
    for i, (metric, name) in enumerate(zip(METRICS, names)):
        top = 262 + i*94
        label(760, top+12, name, 20)
        for j, layout in enumerate(LAYOUTS):
            row = next(s for s in summaries if s["layout"] == layout and s["metric"] == metric)
            value = row["mean_mm"]
            end = chart_x+chart_w*value/axis_max
            y = top+j*26
            draw.rectangle((chart_x, y, end, y+17), fill=colors[layout])
            label(end+8, y-2, f"{value:.3f}", 18)
    image.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=20261205)
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    if args.trials < 2 or args.seed < 0:
        parser.error("Expected at least two trials and a nonnegative seed")
    args.out.mkdir(parents=True, exist_ok=True)
    rows = simulate(args.trials, args.seed)
    summaries, differences = summarize(rows)
    write_table(args.out / "trials.csv", rows)
    write_table(args.out / "summary.csv", summaries)
    write_table(args.out / "paired_differences.csv", differences)
    plot(summaries, args.out / "mean_errors.png")


if __name__ == "__main__":
    main()

# When a good fiducial fit misses a remote target

A synthetic study of 3D point-based rigid registration for imaging and robotics. Eight matched fiducials estimate a pose. How much does their spacing matter when the point of interest lies 100 mm from their centroid?

Across 5,000 paired trials, shrinking the fiducial cube from 80 mm to 20 mm per side increased mean error at the remote target by **3.170 mm**. The paired 95% Monte Carlo interval was **3.119 to 3.221 mm**. Mean residual error at the fitted fiducials changed by less than 0.001 mm. A residual measured at the points used to estimate a pose can therefore conceal a substantial error at a different point.

| Mean trial metric (mm) | Spread | Clustered |
|---|---:|---:|
| Fiducial registration error (FRE) | 2.095 | 2.094 |
| Target registration error (TRE), 5 mm from centroid | 0.795 | 0.826 |
| TRE, 100 mm from centroid | 1.389 | 4.559 |

![Scaled orthographic view of both fiducial cubes and held-out targets, next to the mean FRE and near and remote TRE](results/mean_errors.png)

## Reproduce

From this directory, with Python 3.12, run the following commands. The committed results use seed 20261205.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python study.py --trials 5000 --seed 20261205 --out results
```

The [study protocol](PROTOCOL.md) defines the coordinate convention, metrics, uncertainty calculation and scope. [Trial records](results/trials.csv) preserve the trial IDs used for paired comparisons. The [metric summaries](results/summary.csv) include root mean square and 95th percentile errors, and the [paired differences](results/paired_differences.csv) report Monte Carlo precision.

## Provenance

This portfolio demonstrator was created with AI assistance for implementation, tests and documentation. All observations are simulated. The pose, geometries, noise model and analysis choices are specified here so the work can be reproduced independently.

# Study protocol

## Question and hypothesis

For fixed fiducial count and localization precision, does shrinking a symmetric fiducial layout increase the error at an independent target? A small rotation error displaces a point farther as its perpendicular distance from the rotation axis increases. Wider fiducial spacing should constrain rotation more tightly. The comparison at 5 mm provides a near-centroid reference.

## Data generation

1. Use the eight corners of a cube centered on the origin in millimetres. The spread configuration has half-width 40 mm along each axis. The clustered configuration has half-width 10 mm.
2. Map the noiseless source to the destination by a 30-degree right-handed rotation around the z axis and a translation of (24, −12, 8) mm. Point identities are known and ordered.
3. Sample independent Gaussian localization errors in each frame with zero mean and standard deviation 1 mm per coordinate. Thus the expected squared 3D fiducial localization error (FLE) in each frame is 3 mm². Distinct coordinates, points, frames and trials receive independent draws. The two layouts within a trial reuse precisely the same pair of noise arrays, which pairs their outcomes.
4. Fit the rigid transform to the noisy point pairs. Center both arrays, compute the SVD of their cross-covariance, and correct the final singular direction to enforce a proper rotation. In row notation the fitted mapping is X Rᵀ + t. Reject cross-covariances with numerical rank below two.
5. Evaluate the transform at the noiseless source targets (5, 0, 0) and (100, 0, 0) mm. Compare each mapped point to its known destination. Both targets are held out of the fit. The remote target lies beyond the fiducial cube for both layouts.

## Outcomes and uncertainty

FRE is the square root of the mean squared Euclidean residual across the eight fitted correspondences in a single trial. TRE is the Euclidean distance between the fitted and true destination of a target. The target measurement has no localization noise, isolating the effect of pose estimation. The mean, root mean square and empirical 95th percentile in the summary table are computed across trial-level outcomes. FRE is already an RMS within each trial.

The primary contrast is clustered minus spread TRE at 100 mm. For each metric, subtract within trial and average those differences. The approximate 95% Monte Carlo interval is the mean difference plus or minus 1.96 times its sample standard deviation divided by the square root of the number of trials. This describes uncertainty due to finite simulation size under the specified model. Differences across real patients, devices or operators require separate data.

## Scope

The design varies cube size at fixed orientation, centroid, fiducial count and noise level. Targets are sampled along one direction. Conclusions apply to these configurations. Anisotropy, systematic calibration bias, outliers, incorrect correspondence, tissue deformation and target localization uncertainty could change the results. The experiment uses no images, patient records, robot hardware or clinical measurements. No performance threshold for a clinical procedure was evaluated.

## Methodological references

- Arun KS, Huang TS, Blostein SD. Least-squares fitting of two 3-D point sets (1987). The implementation uses the SVD approach to absolute orientation. [PubMed](https://pubmed.ncbi.nlm.nih.gov/21869429/)
- Fitzpatrick JM, West JB, Maurer CR Jr. Predicting error in rigid-body point-based registration (1998). Distinguishes fiducial localization, fiducial registration and target registration error. [PubMed](https://pubmed.ncbi.nlm.nih.gov/9874293/)
- West JB and colleagues. Fiducial point placement and the accuracy of point-based, rigid body registration (2001). Discusses how marker geometry affects target error. [PubMed](https://pubmed.ncbi.nlm.nih.gov/11322441/)

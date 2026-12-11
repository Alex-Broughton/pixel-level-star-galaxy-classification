# In-Band SED Slopes for Star–Galaxy Separation with LSSTCam QE Variation

### Project Context
* **Goal:** Show that u- and g-band in-band slopes, measured from focal-plane QE variation across DP2 visits, separate stars from galaxies where LSST broadband colors are confusable.
* **Timeline:** No strict deadline; phases follow paper Sections 2–7 in order.
* **Constraints/Tools:** Solo project; Python notebooks at S3DF with the LSST stack; DP2 Butler; binned monochromatic flats (DM-52142); Euclid Q1 (on S3DF), Gaia DR3, HST-ACS COSMOS labels; git.

## Phase 1: Instrument Model & Template Library
- [x] Normalize superpixel monochromatic QE curves across the focal plane for u and g.
- [x] Build the passband model $S_{\rm std}(\lambda)[1+\delta(\lambda,x)]$ per superpixel and filter.
- [x] Assemble stellar templates (Pickles, BOSZ) spanning type, metallicity, gravity, and white dwarfs.
- [x] Assemble galaxy templates (Brown+14, COSMOS, FSPS) redshifted over $0<z<3$ with IGM absorption.
- [x] Verify template completeness against DP2 color–color loci and spectroscopic samples.

## Phase 2: Motivation & Theory (Sections 2–3)
- [x] Derive the per-visit magnitude shift $\Delta m(x)$ as linear in in-band slope.
- [x] Quantify second-order (curvature) terms to justify the first-order slope approximation.
- [x] Compute synthetic u- and g-slopes for every template across the focal plane.
- [x] Plot u-slope and g-slope against colors, magnitude, spectral type, and redshift.
- [x] Identify color regions where stars and galaxies overlap but slopes separate.
- [x] Forecast slope S/N versus magnitude given visit counts and ~5 mmag calibration noise.

## Phase 3: Field Selection & Truth Labels (Section 4)
- [x] Confirm per-field depths, visit counts, and u/g coverage from RTN-115 tables.
- [x] Adopt COSMOS as primary field, using HST-ACS morphology labels in its 1.7 deg² core.
- [x] Cross-match ECDFS and EDFS with Euclid Q1 (EDF-F, EDF-S) for g-band checks.
- [x] Supplement bright-star labels with Gaia DR3 parallaxes and proper motions.
- [x] Select isolated objects using blendedness, neighbor distance, and deblender flags.
- [x] Measure the magnitude where each label source's purity drops below threshold.

## Phase 4: DP2 Slope Measurement & Validation (Section 4)
- [x] Extract forced single-visit photometry with focal-plane positions for selected objects.
- [x] Fit per-object u- and g-slopes from visit residuals against superpixel $\delta(\lambda,x)$.
- [x] Propagate calibration noise and visit-level systematics into slope uncertainties.
- [x] Assign best-fit templates to objects with spectroscopic redshifts (zCOSMOS, DEIMOS 10k).
- [x] Compare measured slopes with analytic template predictions for the spectroscopic sample.
- [x] Run null tests using shuffled focal-plane positions and flat-SED calibration stars.

## Phase 5: Results, Limitations & Paper (Sections 5–7)
- [x] Define S/G cuts in slope–color space and report purity and completeness.
- [x] Break down performance by class: stellar types, white dwarfs, compact and extended galaxies.
- [x] Plot S/G separation versus galaxy redshift at fixed magnitude bins.
- [x] Quantify slope bias from sky-background SED and atmospheric extinction variation.
- [x] Outline single-visit limits, GCL member proper motions, and ML classifiers as future work.
- [x] Draft paper Sections 1–7 and commit all figure-producing notebooks.

## Definition of Done
- Slope-based cuts beat a color-only baseline in S/G purity and completeness against space-based truth.
- Measured slopes match template predictions within uncertainties for the spectroscopic sample.
- Paper draft is complete, with every figure reproducible from committed notebooks.

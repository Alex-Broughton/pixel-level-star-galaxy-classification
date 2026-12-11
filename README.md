# In-Band Slopes from LSST Broadband Photometry

This project recovers sub-band spectral information from LSST broadband photometry. LSSTCam's quantum efficiency varies across the focal plane by up to ±5–10% in u and g, so an object's measured magnitude shifts from visit to visit by an amount that depends on its SED shape within the band. Each passband is modeled as $S_{\rm std}(\lambda)\,[1 + \delta(\lambda, x)]$, with $\delta$ measured from monochromatic flats. Fitting the resulting mmag-level residuals across many visits yields a per-object in-band slope. The main challenge is detecting these residuals against roughly 5 mmag of u-band calibration noise in DP2.

## Goals

1. Produce u- and g-band slope estimates for the deep coadd object tables.
2. Test star–galaxy separation in DP2 (COSMOS, with ECDFS as a g-band check) against HST, Euclid Q1, and Gaia labels.
3. Define cuts in SED-shape space that improve star–galaxy separation, and show how they behave across object classes and galaxy redshift.
4. Assess any benefit for photometric redshifts and color-based deblending.

## Layout

* `notebooks/` analysis notebooks
* `python/` scripts (kept minimal)
* `data/` inputs and outputs (not tracked)
* `plots/` figures (not tracked)

## Monochromatic QE curves

`python/monochromatic_qe.py` reads the binned monochromatic flats (`cpMonochromaticFlatBinned`, DM-52142) for all LSSTCam science detectors and writes `data/monochromatic_qe_<scan>.parquet`, with superpixels `(detector, itl, xf, yf)` as rows (focal plane position in mm) and wavelengths (nm) as columns. Run once per scan at S3DF with the LSST stack set up:

```bash
python python/monochromatic_qe.py none
python python/monochromatic_qe.py u
```

`notebooks/superpixel_qe_norm.ipynb` normalizes these curves across the focal plane and writes `data/relative_qe_<band>.parquet` for u (u filter scan, 340–400 nm) and g (unfiltered scan, 400–560 nm). Each wavelength is divided by its focal-plane median and each superpixel by its band mean, leaving the chromatic response only. Detector-edge, faint, and contaminated superpixels are masked.

`notebooks/passband_model.ipynb` builds per-superpixel passbands $S_{\rm std}(\lambda)[1+\delta(\lambda,x)]$ on a 1 nm grid and writes `data/passband_<band>.parquet` and `data/passband_std_<band>.parquet`. $S_{\rm std}$ is the [throughputs](https://github.com/lsst/throughputs) v1.9 `baseline/total_<band>.dat`, downloaded to `data/throughputs/`. The g band also folds in the per-detector Materion filter curves from obs_lsst_data. $\delta$ has zero photon-weighted mean over $S_{\rm std}$.

`notebooks/stellar_templates.ipynb` downloads BOSZ 2024 (R=500, Teff ≥ 3500 K, seven metallicities), empirical M0–M5 dwarf spectra from the X-shooter Spectral Library (ESO archive; XSL targets whose brightest Gaia DR3 neighbor has parallax > 10 mas and 1.8 < BP−RP < 4, UVB and VIS arms joined, selection cached in `data/xsl_mdwarfs.parquet`), and Koester DA white dwarf models (log g = 8, SVO) into `data/templates/`, combines them with the Pickles library in `~/data/spectra/pickles`, and writes `data/stellar_templates.parquet` (f_λ on a 1 nm grid from 300 to 1100 nm, indexed by library, name, Teff, log g, [M/H]). It also weights each template by TRILEGAL stars (`lsst_sim.simdr2` at NOIRLab Astro Data Lab) within 1° of COSMOS, matched in dereddened ugriz (riz only for r − i > 0.6, since TRILEGAL's model u and g are too faint for M dwarfs), and writes `data/stellar_template_weights.parquet` (stars per deg² in i-magnitude bins from 16 to 25).

`notebooks/galaxy_templates.ipynb` downloads the Brown+14 atlas (MAST), the 31 COSMOS templates (LePhare), and the 12 EAZY FSPS QSF v3 templates into `data/templates/`, adds Calzetti dust (E(B−V) 0.1–0.5) and UV-SFR-scaled emission-line variants of the 23 spiral and starburst COSMOS templates (425 SEDs in total), redshifts them over 0.02 ≤ z ≤ 2.98 (Δz = 0.02) with Madau (1995) IGM absorption, and writes `data/galaxy_templates.parquet` on the same grid as the stellar templates, indexed by library, name, z. It also writes `data/qso_templates.parquet`: eight LePhare type 1 quasar templates over 0.1 ≤ z ≤ 3.95, unweighted, used by the completeness tests. Each template is weighted by COSMOS2020 galaxies (IRSA `cosmos2020c`, clean area, 16 < i < 25), matched at their LePhare photo-z in CFHT u and HSC grizy colors, and written to `data/galaxy_template_weights.parquet` (galaxies per deg² in i-magnitude bins). Run `stellar_templates.ipynb` first, since the galaxy notebook reads the stellar weights. Both notebooks read the LSST throughputs from `data/throughputs/total_<band>.dat` for u, g, r, i, and z.

`notebooks/template_completeness.ipynb` runs on the Rubin Science Platform. It compares the weighted templates with DP2 COSMOS (tract 9813): color–color loci of point and extended sources; the best star, galaxy, and quasar fit (χ²) of every object in ugriz; zero-point offsets from the residuals of bright stars, with coverage recomputed after removing them; a fit at the known redshift for objects matched to DEIMOS 10k and zCOSMOS-bright (IRSA), and weighted template color distributions at 20 < i < 23. Upload the three template parquet files (stellar, galaxy, quasar), the two weight files, and `throughputs/total_{u,g,r,i,z}.dat` to `data/` first. It writes `data/template_completeness_dp2.parquet` (per-object fits and stellar residuals) and `data/template_specz_dp2.parquet` (fits at the spectroscopic redshift).

## In-band slope model (Phase 2)

`notebooks/slope_model.ipynb` derives the per-visit shift $\Delta m(x) \simeq -1.0857\,\beta\,D_1(x)$, where $\beta$ is the photon-weighted $f_\nu$ slope through the standard passband and $D_1(x)$ the slope sensitivity of each superpixel. It checks the linear model against exact shifts through 2000 sampled superpixel passbands and writes `data/stellar_slopes.parquet` and `data/galaxy_slopes.parquet` (true and recovered slopes, curvature, shift amplitudes, and model residuals per template) and `data/slope_sensitivity.parquet` ($D_1$ per superpixel).

`notebooks/slope_separation.ipynb` plots the recovered slopes against color, temperature, redshift, and magnitude, finds the color cells where stars and galaxies mix and how well slopes separate them there, and forecasts the slope error against magnitude for given visit counts, single-visit depth, and 5 mmag calibration noise.

## Fields and truth labels (Phase 3)

`notebooks/truth_labels.ipynb` summarizes DP2 COSMOS, ECDFS, and EDFS depths and visit counts (RTN-115) with the slope reach they imply, and builds label catalogs in `data/labels/`: HST ACS `mu_class` in COSMOS (IRSA `acs_iphot_sep07`), Euclid DR1 deep-survey VIS point-like probability in ECDFS and EDFS (IRSA `euclid_dr1_mer_catalogue_deep_survey`), Gaia DR3 stars with significant parallax or proper motion moved to the DP2 epoch (IRSA `gaia_dr3_source`), and TRILEGAL star counts per field.

`notebooks/dp2_truth_match.ipynb` runs on the RSP. It reads DP2 Object tables over each field, flags isolated objects (deblender flags, i blendedness < 0.05, no neighbor within 2″, clean pixels), matches the labels within 0.5″, and runs a ugriz star-versus-galaxy template color test on labeled isolated objects. Upload `data/labels/` along with the stellar and galaxy templates, galaxy weights, and throughputs. It writes `data/dp2_labels_<field>.parquet`.

`notebooks/label_purity.ipynb` reads those tables locally and measures the isolated fraction, DP2 morphology (point-source purity and star completeness) against HST, label agreement with Gaia, the Gaia-confirmed fraction of HST stars, and star-label purity from the color test, with the galaxy-like rate of true stars from the faintest Gaia stars injected at fainter magnitudes and that of contaminants from HST galaxies that DP2 calls point sources.

## DP2 slope measurement (Phase 4)

`notebooks/dp2_slopes.ipynb` runs on the RSP. For isolated COSMOS objects with i < 23 and an HST or Gaia label, it queries u and g single-visit PSF fluxes from `dp2.ForcedSource` by objectId, places each measurement on the focal plane with the visit WCS (`visit_summary`) and the LSSTCam geometry, looks up the slope sensitivity of the nearest superpixel, removes a gray offset per visit, and fits each object's in-band slope with 5 mmag of calibration noise per visit. It compares the measured slopes with the recovered slopes of each object's best-fit template (at the spectroscopic redshift where one exists), runs a null test with shuffled focal-plane positions, and writes `data/dp2_slopes_cosmos.parquet`. Upload `slope_sensitivity.parquet`, `stellar_slopes.parquet`, and `galaxy_slopes.parquet` first.

`notebooks/dp2_slope_fits.ipynb` refits the slopes locally from the saved single-visit measurements (`data/dp2_forced_cosmos.parquet`, `data/dp2_visits_cosmos.parquet`). It compares the raw sensitivity map, smoothed maps, and an added airmass term by the gain of measured against predicted bright-star slopes; measures each object's lever arm and the excess per-visit scatter; splits the sensitivity map into radial, sensor-type, per-detector, and within-detector parts with a separate gain for each; and compares the measured and predicted u slopes of bright stars against u − g to locate the u-band failure.

## Star–galaxy separation (Phase 5)

`notebooks/slope_classification.ipynb` builds a calibrated sensitivity map (radial part kept, detector-scale part scaled by the gains in `data/detector_scale_gains.parquet`, which `dp2_slope_fits.ipynb` measures on the even-objectId half of the stars), corrects each visit for color-dependent extinction from the object's best-fit template, refits the slopes, and tests the calibration on the odd-objectId half, including a null test on stars with nearly flat predicted slopes. It then compares star selections by DP2 morphology, ugriz colors, and colors plus slopes against HST by magnitude, class, and COSMOS2020 photometric redshift, and estimates the extinction and sky-background slope biases (`data/throughputs/atmos_{10,15}_aerosol.dat`, `darksky.dat`). It writes `data/dp2_classification_cosmos.parquet`.

`notebooks/superpixel_qe.ipynb` plots the detector 8 superpixel curves and compares them with the stored `transmission_sensor` curve from [obs_lsst_data](https://github.com/lsst/obs_lsst_data), expected to be cloned next to this repository. The amplifier comparison needs the LSST stack (`obs_lsst`).

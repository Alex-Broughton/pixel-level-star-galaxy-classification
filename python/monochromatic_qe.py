"""Per-superpixel monochromatic flat response for LSSTCam science detectors.

Writes data/monochromatic_qe_<scan>.parquet, indexed by superpixel (detector, itl,
xf, yf) with focal plane position in mm and one column per wavelength in nm.

    python python/monochromatic_qe.py none
    python python/monochromatic_qe.py u
"""

import argparse
from pathlib import Path

import pandas as pd
from lsst.daf.butler import Butler

COLLECTIONS = {
    "none": "u/erykoff/LSSTCam/calib/DM-52142/monochromatic-none-scan-0520/monochromaticQEGen.20260521a",
    "u": "u/erykoff/LSSTCam/calib/DM-52142/monochromatic-u-scan-0520/monochromaticQEGen.20260521a",
}
N_SCIENCE_DETECTORS = 189

parser = argparse.ArgumentParser()
parser.add_argument("scan", choices=COLLECTIONS)
parser.add_argument("--repo", default="embargo")
args = parser.parse_args()

butler = Butler(args.repo)
refs = butler.query_datasets("cpMonochromaticFlatBinned", collections=[COLLECTIONS[args.scan]], limit=None)

frames = []
for ref in refs:
    binned = butler.get(ref, parameters={"strip_astropy_meta_yaml": False})
    frame = binned["detector", "itl", "xf", "yf", "value"].to_pandas()
    frame["wavelength"] = binned.meta["wavelength"]
    frames.append(frame[frame.detector < N_SCIENCE_DETECTORS])
    print(f"{binned.meta['wavelength']} nm: {len(binned)} superpixels", flush=True)

curves = pd.concat(frames).pivot_table(index=["detector", "itl", "xf", "yf"], columns="wavelength", values="value")
out_path = Path(__file__).resolve().parents[1] / "data" / f"monochromatic_qe_{args.scan}.parquet"
curves.rename(columns=str).to_parquet(out_path)
print(f"wrote {out_path}: {len(curves)} superpixels, {curves.shape[1]} wavelengths")

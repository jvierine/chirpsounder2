"""Compare a 25 MS/s Digisonde search to 99 whole-window permutations.

Run in a scratch directory with iono-digisonde-tracks and the search HDF5.
The original survey is read only. Windows without candidates are left empty.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import h5py
import numpy as np


def compare(survey, tracker, scratch):
    source = scratch / "input.h5"
    output = scratch / "tracks.h5"
    shutil.copyfile(survey, source)
    with h5py.File(source) as f:
        indices = f["sample_index"][:]
        checks = f["code_checks/sample_index"][:]
        times, mapping = np.unique(indices, return_inverse=True)
        check_mapping = np.searchsorted(times, checks)
        if not np.isin(checks, times).all():
            raise ValueError("Code check has no corresponding candidate window")

    rng = np.random.default_rng(20261220)
    metrics = []
    for trial in range(100):
        # Move every candidate and its verification result together.
        order = rng.permutation(times) if trial else times
        with h5py.File(source, "r+") as f:
            f["sample_index"][:] = order[mapping]
            f["code_checks/sample_index"][:] = order[check_mapping]
            f["time_unix"][:] = order[mapping] / 25e6
        subprocess.run([tracker, source, output], check=True, stdout=subprocess.DEVNULL)
        with h5py.File(output) as f:
            support = f["supporting_windows"][:]
            matches = f["code_matches"][:]
            metrics.append([len(support), max(support, default=0), max(matches, default=0)])
        output.unlink()
    return np.asarray(metrics)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 shuffle.py survey.h5")
    with tempfile.TemporaryDirectory(dir=".") as scratch:
        data = compare(sys.argv[1], Path("iono-digisonde-tracks").resolve(), Path(scratch))
    print("Columns: track count, most supporting windows, most matches per track")
    print("Observed", data[0])
    print("Controls (5th, 50th, 95th percentiles)", np.percentile(data[1:], [5, 50, 95], axis=0))
    print("Controls at least as large as observed, out of 99", (data[1:] >= data[0]).sum(axis=0))

"""Replay whole seconds of a 100 kHz/s sweep from the W2NAF 25 MS/s ring."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h5py
import numpy as np
from scipy import fft


def extract(path, second):
    with h5py.File(path) as f:
        idx = f["rf_data_index"][:]
        assert (
            idx.shape == (1, 2)
            and int(idx[0, 0]) == int(path.name[3:-7]) * 25000000
            and idx[0, 1] == 0
        )
        raw = f["rf_data"][:, 0]
        assert raw.shape == (25000000,) and raw.dtype.descr == [
            ("r", "<i2"),
            ("i", "<i2"),
        ]
    # Integer-Hz phase repeats at whole seconds. Dechirp before decimating.
    x = raw.view("<i2").reshape(-1, 2).astype("f").view("F").reshape(100, 250000)
    t = np.arange(250000) / 25e6
    base = np.exp(-2j * np.pi * (50000 * t * t)).astype("F")
    # 10 ms FFT, integer bin shift and guarded band around the chirp.
    y = fft.fft(x * base, axis=1, overwrite_x=True)
    k = ((sweep_bins + second * 1000 - 125000)[:, None] + offsets) % 250000
    return fft.ifft(y[np.arange(100)[:, None], k], axis=1).ravel() / 500


sweep_bins = np.arange(100) * 10
offsets = np.rint(np.fft.fftfreq(500) * 500).astype(int)
if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("epoch", type=int)
    p.add_argument("start", type=int)
    p.add_argument("end", type=int)
    p.add_argument("--workers", type=int, default=4)
    args = p.parse_args()
    files = {
        int(f.name[3:-7]): f
        for f in Path("/mnt/ramdisk/hf25/ch0").glob("*/rf@*.000.h5")
    }
    with ThreadPoolExecutor(args.workers) as pool:
        z = np.stack(
            list(
                pool.map(
                    lambda s: extract(files[args.epoch + s], s),
                    range(args.start, args.end),
                )
            )
        )
    np.save(f"{args.epoch}-{args.start}.npy", z)
    print(args.epoch, z.shape)

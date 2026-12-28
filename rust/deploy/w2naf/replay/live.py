"""Local, independent paired LFM products. Never upload or replace station data."""

import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h5py
import numpy as np
from compare import clean, integrate, power
from extract import extract

archive = Path.home() / "data/chirpsounder2"
output = Path.home() / "data/w2naf-rfi"
ring = Path("/mnt/ramdisk/hf25/ch0")


def save(path, epoch, start, z):
    x = power(z)
    y = integrate(clean(z))
    with h5py.File(path.with_suffix(".partial"), "w") as h:
        h.attrs.update(
            station="W2NAF",
            epoch=epoch,
            rate_hz_s=100000,
            units="dB above local median power",
            integration_s=0.5,
            algorithm="stationary carrier suppression and robust amplitude limiting v1",
        )
        h["frequency_hz"] = (start + np.arange(len(x)) * 0.5 + 0.25) * 100000
        h["apparent_range_km"] = np.arange(1200) * 2 * 299792.458 / 100000
        for label, a in [("unfiltered_db", x), ("filtered_db", y)]:
            h.create_dataset(
                label, data=a[:, :1200].astype("f"), compression="gzip", shuffle=True
            )
    path.with_suffix(".partial").replace(path)


def run():
    output.mkdir(exist_ok=True)
    now = time.time()
    seconds = {int(f.name[3:-7]): f for f in ring.glob("*/rf@*.000.h5")}
    days = {time.strftime("%Y-%m-%d", time.gmtime(t)) for t in (now, now - 900)}
    candidates = []
    for day in days:
        for p in (archive / day).glob("lfm_ionogram-unknown-W2NAF-ch0-000-*.h5"):
            epoch = int(p.stem.split("-")[-1].split(".")[0])
            if 260 < now - epoch < 735 and not (output / f"pair-{epoch}.h5").exists():
                candidates.append((epoch, p))
    for epoch, p in sorted(candidates, reverse=True):
        with h5py.File(p) as h:
            if h["rate"][()] != 100000 or int(h["t0"][()]) != epoch:
                continue
        # Exclude the receiver band edges. Never fill missing voltage with zeros.
        if not all(epoch + i in seconds for i in range(10, 245)):
            continue
        print("Replaying", epoch, flush=True)
        with ThreadPoolExecutor(2) as pool:
            z = np.stack(
                list(
                    pool.map(
                        lambda i, t=epoch: extract(seconds[t + i], i), range(10, 245)
                    )
                )
            )
        save(output / f"pair-{epoch}.h5", epoch, 10, z)
        print("Saved", epoch, flush=True)
        break


if __name__ == "__main__":
    run()

"""Compare identical dechirped voltages, with and without stationary RF suppression."""

import numpy as np
from scipy import fft, ndimage


def clean(z):
    # Undo the 100 kHz/s slope locally. Over 20 ms, a stationary
    # interferer occupies a few 50 Hz bins and an echo sweeps 2 kHz.
    a = z.ravel()
    t = np.arange(1000) / 50000
    w = np.sin(np.pi * t / 0.02).astype("f")
    rot = np.exp(1j * np.pi * 1e5 * t**2).astype("F")
    out = np.zeros_like(a)
    for k in (0, 500):
        n = (a.size - k) // 1000
        b = a[k : k + 1000 * n].reshape(-1, 1000)
        y = fft.fft(b * (w * rot), axis=1)
        amp = np.abs(y)
        # Robust local reference, approximately 5 kHz wide.
        ref = np.median(amp.reshape(n, 10, 100), axis=2)
        ref = ndimage.median_filter(ref, size=(1, 3), mode="wrap")
        ratio = amp / np.maximum(np.repeat(ref, 100, axis=1), 1e-12)
        # A fixed RF carrier moves 40 bins per frame in the tracking band.
        # Require evidence in both adjacent frames so an echo is protected.
        mask = np.zeros_like(ratio, dtype=bool)
        mask[1:-1, 40:-40] = (ratio[:-2, 80:] > 2.5) & (ratio[2:, :-80] > 2.5)
        y *= np.where(mask, np.minimum(1, 3 / np.maximum(ratio, 1e-12)), 1)
        out[k : k + 1000 * n] += (fft.ifft(y, axis=1) * (w * rot.conj())).ravel()
    out[:500] = a[:500]
    out[-500:] = a[-500:]
    return out.reshape(z.shape)


def power(z):
    # Same 0.5 s coherent integration, 6 km resolution for both arms.
    x = z.reshape(-1, 25000)
    p = abs(fft.fft(x.conj() * np.hanning(25000).astype("f"), axis=1)) ** 2
    return 10 * np.log10(
        np.maximum(
            p
            / np.maximum(
                np.median(np.concatenate((p[:, :1500], p[:, -1500:]), axis=1), axis=1)[
                    :, None
                ],
                1e-20,
            ),
            1e-12,
        )
    )


def integrate(z, duration=0.5, clip=2.5):
    a = z.ravel()
    # Keep a guarded band around expected propagation delays.
    q = fft.fft(a.reshape(-1, 25000), axis=1)
    q = np.concatenate((q[:, :2000], q[:, -2000:]), axis=1)
    b = fft.ifft(q, axis=1).ravel()
    level = np.median(abs(b.reshape(-1, 4000)), axis=1)
    cap = np.repeat(level, 4000) * clip
    b = b * np.minimum(1, cap / np.maximum(abs(b), 1e-12))
    n = int(8000 * duration)
    b = np.pad(b, (int((n - 4000) / 2),) * 2)
    frames = np.lib.stride_tricks.sliding_window_view(b, n)[::4000]
    p = abs(fft.fft(frames.conj() * np.hanning(n).astype("f"), axis=1)) ** 2
    m = int(duration * 2)
    near = np.concatenate((p[:, : 1500 * m], p[:, -1500 * m :]), axis=1)
    p = np.roll(p, m // 2, axis=1).reshape(len(p), -1, m).max(axis=2)
    return 10 * np.log10(
        np.maximum(p / np.maximum(np.median(near, axis=1)[:, None], 1e-20), 1e-12)
    )

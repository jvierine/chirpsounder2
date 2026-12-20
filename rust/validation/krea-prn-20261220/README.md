# KREA PRN processing, 20 December 2026

All times are UTC. The four-core i5-7500 was missing about half the scheduled
frequencies. The 07:25 products contained 54/120 Kiruna dwells and 120/240
Montelibretti dwells. The receiver reported zero missing samples and zero
UHD overflows. Cores 0 and 1 were saturated while the NIC and acquisition
cores had spare capacity. Temporarily expanding affinity and the PRN quota
did not bring processing below the one-second dwell budget.

## Repair

Use the generic Linux x86-64 iono-prn build with contiguous typed Digital RF
reads (see a5a6ca8 and the rdigital_rf pin at 8419ce10). The installed build
was checked against the November 16 DOB deployment manifest. Both machines
use libhdf5_serial.so.103. Only the executable was reused. KREA retained its
own 25 MS/s input, timing, transmitter schedules, range gates, control codes
and detection thresholds. The station-local OpenBLAS installer under
rust/deploy/openblas configured one thread per worker. OpenBLAS alone was
insufficient with the old reader.

| Binary | SHA-256 |
| --- | --- |
| Previous | `0504162f4244c9bd36fab5e7dce0a7b792ba4f8a28bb41e57e704d6eb8b19743` |
| Installed | `8b283495b902d51056ca8e72bb69858ad0faa4b355fc4d2d27f7ffd69a5f358e` |

The previous binary is retained on KREA in ~/prn-check-20261220/previous-prn.
The two iono-prn@ services restarted at 07:30:25. The recorder stayed up.
Original CPU affinity (0–1) and shared quota (150%) were restored.

## Checks

Replayed one 4 MHz dwell per transmitter against the same samples with the
old and new binaries. The test profiles retained dense candidate SNR in
separate output directories. All 768 candidate bins per dwell and the
code-identity margins agreed at rtol=atol=2e-5. Both sparse outputs were
empty on these samples. Kiruna compute time fell from 1.755 s to 0.165 s
and Montelibretti from 2.018 s to 0.150 s.

Use the HDF5 frequency_complete mask to distinguish a missing measurement
from a measured frequency with no echo above the identity and SNR gates.
The public scheduler alert includes the last 15 minutes of losses and is
subject to the station publication interval.

By 07:46 all seven complete Kiruna sweeps beginning at 07:31 through
07:43 contained 120/120 frequencies. Both complete Montelibretti sweeps
(07:35 and 07:40) contained 240/240. The 07:30 Montelibretti sweep spans
the restart and contains 235/240. The post-restart logs had zero skips.
For 126 Kiruna and 99 Montelibretti logged dwell timings, median / p95 /
maximum compute seconds were 0.212 / 0.315 / 0.444 and 0.235 / 0.344 / 0.421
respectively. The 07:46 recorder check still reported zero sample loss and
zero overflows. A low-priority, intermittent Digisonde survey overlapped
these checks from 07:38:19 onward.

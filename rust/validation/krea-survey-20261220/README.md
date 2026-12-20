# KREA sounder search, 20 December 2026

## Dynamic spectra

![KREA folded spectra](sweeps.png)

In the 07:00–07:30 UTC archive, two upward sweeps recur. The first
extrapolated zero-frequency times in this interval are approximately
07:02:15 (125 kHz/s, 480 s spacing) and 07:02:55 (250 kHz/s, 450 s spacing).
These are receive-side reference times, not measured transmission times.

The image folds four passes per rate, using 0.5 s spectra and the maximum
over groups of four 3052 Hz bins. The dB display removes fixed channels,
broadband variations and local frequency/time backgrounds, clips residuals
to −3 to 10 dB, then averages the aligned frames. A four-bin vertical
maximum filter makes narrow features visible. The plot was rendered with
rustplotlib FieldView. The two axes start at different times. No fitted
tracks are overlaid. Horizontal stripes include broadcast interference.

## Independent waveform checks

The 125 kHz/s receiver detections cluster about 29 ms after the nominal
intercept. For the predicted 07:42:15 pass, seven 0.2 s voltage slices at
19.00–23.50 MHz in 0.75 MHz steps showed a residual of −3715 to −3565 Hz
after 125 kHz/s dechirping, consistent with this offset. Each test mixed
the predicted frequency to baseband relative to the 12.5 MHz receiver
center, summed blocks of 100 samples, removed a trial quadratic phase and
computed a 5 Hz resolution FFT. No raw voltage was transferred.

On the predicted 07:47:55 pass, ten slices at 15–24 MHz in 1 MHz steps
showed a consistent −7330 to −6985 Hz residual after 250 kHz/s dechirping
(27.94–29.32 ms). Both sweeps are consistent with continuous linear chirps.
The similar time offsets alone do not establish a common transmitter.

## Sampled Digisonde search

The finite KREA survey started at 07:38:19 UTC. A single idle-priority
worker searched 0.7–24.5 MHz for 5 and 10 ms pulse recurrence. The 160 ms
windows were spaced 1.28 s apart (12.5% coverage). Each window retained
up to 48 frequency-stratified candidates. One candidate every fourth
window was checked against complementary codes, rotating the search band.
A missed weak or intermittent signal remains possible.

To reproduce the controls, put the matching iono-digisonde-tracks binary in
a scratch directory and run `python3 shuffle.py survey.h5` there with h5py
and NumPy. The script runs the tracker on the unmodified order and 99
permutations, preserving simultaneous frequencies, code checks and the
distribution of observing times. This tests whether temporal ordering
contributes to the detected tracks. It destroys temporal correlation of
interference as well as any real sweeps, so it does not provide calibrated
false-alarm probabilities.

All 516 planned windows were processed. There were 22,746 candidates and
five isolated positive flags among 129 code checks (coherence 0.005–0.012).
The strongest track had 17 supporting windows. Of 99 shuffled runs, 98
equalled or exceeded 17 (median 18). No track had more than one code
match, and 84 shuffled runs had at least one. The tracker reached its
100-track limit, so the count cannot establish an excess. No convincing
Digisonde identification was obtained. The finite jobs exited, with no
persistent changes to the receiver schedule.

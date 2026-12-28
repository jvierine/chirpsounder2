# W2NAF mixed receiver

The original W2NAF launcher starts the legacy ionogram queue alongside
the native global detector. Only this queue calls find_timings to write
parameter files. Do not run another timing scanner or metadata consolidator.

Apply live-timing.patch with patch -p1 in the legacy station checkout only.
The patch targets find_timings.py as archived in python/ at a9e6145.
It uses the native detector's five-column data array, including the preceding
UTC bucket at rollover. It sorts on acquisition time and retains at most
500 hits from the last ten minutes. Native publication can add up to a
minute of latency. This avoids scanning a full day of individual files
ordered by chirp rate and peak number. Existing range gates still apply.
The patch does not remove individual files or change the archive policy.

Install detector-health.sh in ~/.local/lib/chirpsounder2 and both health
units in ~/.config/systemd/user. Run systemctl --user daemon-reload and
systemctl --user enable --now iono-detector-health.timer. Inspect samples
with journalctl --user -u iono-detector-health.service -o cat.
The threshold assumes 25 MS/s and 4194304 samples per block. The guard
uses the current invocation only, requires ten reports and at least an
hour of uptime, and restarts only the detector when more than half of
15 minutes of input was skipped. A restart may lose the unpublished
portion of the current minute. Disable with systemctl --user disable
--now iono-detector-health.timer.

## Spectrum and interference diagnostics

Install the native iono-receiver as ~/bin/iono-receiver-spectrum, spectrum.json
under ~/.config/chirpsounder2 and iono-rust-spectrum.service as a user unit.
Enable with systemctl --user enable --now iono-rust-spectrum.service after
daemon-reload. The existing browser export provides both the relative and
uncalibrated background plots. The station samples 128 Hann FFT windows
per half second. The minute product stores 8192 mean linear powers, one
timestamp and the original half-second sample counts. Power is uncalibrated.
Without spectrum_minute_average the original 120-row output is unchanged.

## Experimental paired replay

The optional replay directory is installed at ~/src/w2naf-replay on W2NAF.
Its timer checks once a minute for a newly saved 100 kHz/s LFM file whose
sweep is still in the ring. Only complete 1–24.5 MHz intervals are accepted.
The station virtual environment supplies NumPy, SciPy and h5py. The timer
can be stopped with systemctl --user disable --now w2naf-rfi.timer.

Files in ~/data/w2naf-rfi contain matched half-second spectra in dB above
the local median before and after suppressing persistent carriers and
limiting amplitude excursions. Each row is a frequency step. The range
axis assumes an integer-second sweep epoch and is an apparent path length.
The comparison is local and separate from published measurements. It cannot
undo receiver overload or distinguish every intermodulation product from
a real sweep. Budget about 4 MB per pair. No original files are deleted.

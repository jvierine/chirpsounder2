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

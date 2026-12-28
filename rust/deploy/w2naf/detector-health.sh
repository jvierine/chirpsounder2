#!/usr/bin/env bash
# Run as the station user. Only restart a detector losing most of its input.
set -euo pipefail
unit=iono-rust-detect.service
get_property() { systemctl --user show "$unit" -p "$1" --value; }
pid=$(get_property MainPID)
[[ "$pid" =~ ^[1-9][0-9]*$ ]] || exit 0
group=/sys/fs/cgroup$(get_property ControlGroup)
invocation=$(get_property InvocationID)
[[ "$invocation" =~ ^[0-9a-f]{32}$ ]] || exit 1
stats=$(
printf 'pid=%s ' "$pid"
awk '/^(VmRSS|VmSwap|VmHWM):/ {printf "%s%sKiB ",$1,$2}' "/proc/$pid/status"
awk '/^(anon|file|slab_reclaimable|slab_unreclaimable|shmem) / {printf "%s=%dKiB ",$1,$2/1024}' "$group/memory.stat"
awk '/^max / {printf "limit_hits=%s ",$2}' "$group/memory.events"
)
# Each update summarizes the preceding minute. Restrict to this invocation
# and require at least ten reports covering a sustained loss, never one spike.
read -r reports skipped < <(
    journalctl --user "_SYSTEMD_INVOCATION_ID=$invocation" --since '15 minutes ago' -o cat --no-pager |
    awk '/W2NAF detector active:/ {for(i=1;i<NF;i++) if($i=="skipped" && $(i+1)~/^[0-9]+$/) {n++;s+=$(i+1)}} END{print n+0,s+0}'
)
echo "${stats}reports=$reports skipped=$skipped"
# 25 MS/s / 4194304 samples per block gives ~5364 blocks in 15 min.
# One hour minimum uptime also limits recovery attempts if the host is busy.
if (( reports >= 10 && skipped > 2682 )) &&
   (( $(ps -p "$pid" -o etimes=) >= 3600 )) &&
   [[ "$(get_property InvocationID)" == "$invocation" ]]; then
    echo "Over half the last 15 minutes lost, restarting detector only"
    systemctl --user try-restart "$unit"
fi

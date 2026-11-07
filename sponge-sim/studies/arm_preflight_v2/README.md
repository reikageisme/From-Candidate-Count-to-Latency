# Offline audit and draft ARM checks

These files do not replace `e5_phone/run.py`. No phone reads, Torch workload,
SSH, deployment or research timing measurement have been executed here.
Local Ubuntu/WSL engineering checks use own-process metadata, sensor fixtures
and a sleeping child; their success does not qualify Android/proot.

- `audit_saved.py` reads existing M6 raw and historical A36 pin summary. It
  recomputes flags, completeness and MDE using the original read-only analyzer,
  asserts agreement with the saved summary and writes a NEW exclusive-create
  JSON. Per-reference raw line numbers and source SHA256 are included.
- `checks.py` contains a proc-stat parser, snapshot comparison, a pure safety
  state machine and an injected own-child supervision contract. Synthetic
  tests cover idle-thread artifacts, bad masks, thread churn/TID reuse,
  thresholds, hysteresis, consecutive interruptions, stale/missing data,
  battery/charging gates, timeout and kill escalation.
- `linux_observe.py` collects raw stat/status and scheduler masks for this
  process's TIDs, checks identity/churn, makes one finite own-TID pin attempt,
  and maps explicitly declared sensor types/units and battery status. It never
  declares a CPU-load/residency PASS from mask readback. Direct reads are
  synchronous; use a bounded adapter rather than calling them in a supervisor.
- `posix_runtime.py` supplies candidate bounded sensor/event helpers and a new
  owned-session process-group adapter. Helper errors/timeouts clean up that
  helper before propagation. Events use exclusive files, fsync and hash ACK;
  an exited worker leader with live group members raises instead of returning
  success. These adapters have local/mock validation only, not phone clearance.
- `local_linux_check.py` is an engineering-only Linux integration check. Its
  saved receipt is `results/arm_observer_local_20261107/native_01/receipt.json`.
  It checks no model, load benchmark, CPU-time gate or phone sensor. It rejects
  an existing output directory; preserve the fixtures and receipt.

Tests, without device/load:

```powershell
python -m pytest sponge-sim/tests/test_arm_preflight_v2.py sponge-sim/tests/test_arm_linux_observe.py sponge-sim/tests/test_arm_posix_runtime.py -q -p no:cacheprovider
```

Audit, using an output path that does not exist:

```powershell
python sponge-sim/studies/arm_preflight_v2/audit_saved.py --output <new-output.json>
```

## Deliberate limits

No complete coordinator or device-qualified runner ships here. Before phone use
it must verify actual sensor IDs/units/permissions, measure reader/logger cost
and composed detection/termination delays, preserve EVERY sensor frame/partial
burst, and validate its owned process group INCLUDING descendants on Android.
The bounded reader retains only its latest frame in memory; a session still
needs a durable telemetry stream. Event helper writes do not by themselves
create that stream. The native check validates a direct sleeping child only,
not Android/proot descendants or parent-death recovery. Missing telemetry/log
ACK must invalidate the session and stop load; no existing raw may be replaced.
No command here is offered for starting a phone experiment.

The 6-second freshness allowance and 180-second safety/worker deadlines in
`Policy` are **draft test defaults**, not previously registered values or
measured feasibility estimates. A cooldown observation does not restart an
aborted burst. The session coordinator and analysis must preserve partial
blocks and their reasons; successful completion alone resets the consecutive
thermal-stop counter. Ordinary 60-second rest and per-sensor baseline+1C/180s
rest logic and a stable-charging window still belong to the future coordinator.
The fixed one-second loop is a draft contract; its cadence plus helper deadlines
and helper/worker TERM/KILL waits must be budgeted together BEFORE any device
registration. Configured timeouts are not proof of actual hardware reaction
bounds or safety under a stalled parent/OS scheduler.

`thread_interval` deliberately produces diagnostics rather than an automatic
profile PASS. Active last-CPU share is not continuous CPU residency. A profile
also needs fresh-process pinning, exact masks for all TIDs, sufficient active
observations, original CPU-time/wall bounds, finite outputs, stable thread
coverage and the new preregistered acceptance rules. Missing TIDs never silently
become good samples. No new result changes the historical four FAILs.

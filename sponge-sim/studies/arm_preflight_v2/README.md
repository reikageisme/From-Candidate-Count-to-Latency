# Offline audit and draft ARM checks

These files do not replace `e5_phone/run.py`. No device reads, Torch workload,
SSH, deployment or new timing measurement have been executed here.

- `audit_saved.py` reads existing M6 raw and historical A36 pin summary. It
  recomputes flags, completeness and MDE using the original read-only analyzer,
  asserts agreement with the saved summary and writes a NEW exclusive-create
  JSON. Per-reference raw line numbers and source SHA256 are included.
- `checks.py` contains a proc-stat parser, snapshot comparison, a pure safety
  state machine and an injected own-child supervision contract. Synthetic
  tests cover idle-thread artifacts, bad masks, thread churn/TID reuse,
  thresholds, hysteresis, consecutive interruptions, stale/missing data,
  battery/charging gates, timeout and kill escalation.

Tests, without device/load:

```powershell
python -m pytest sponge-sim/tests/test_arm_preflight_v2.py -q -p no:cacheprovider
```

Audit, using an output path that does not exist:

```powershell
python sponge-sim/studies/arm_preflight_v2/audit_saved.py --output <new-output.json>
```

## Deliberate limits

No production sensor/OS-child adapter ships here. Before phone use it must
verify sensor IDs/units/permissions, bound read and log latency, persist events
and partial raw, manage only its own child process group (including descendants),
handle OS-specific termination and child-wait exceptions, perform ordinary
per-sensor rest as well as thermal cooldown, and lock its config/source hashes.
The supervisor contract polls synchronously: a blocking adapter would defeat
its deadline. This must be solved and tested in the actual adapter; a passing
fake-child test does not validate Android/proot termination or temperature
response. No command here is offered for starting a phone experiment.

The 6-second freshness allowance and 180-second safety/worker deadlines in
`Policy` are **draft test defaults**, not previously registered values or
measured feasibility estimates. A cooldown observation does not restart an
aborted burst. The session coordinator and analysis must preserve partial
blocks and their reasons; successful completion alone resets the consecutive
thermal-stop counter. Ordinary 60-second rest and per-sensor baseline+1C/180s
rest logic still belong to the future coordinator.

`thread_interval` deliberately produces diagnostics rather than an automatic
profile PASS. Active last-CPU share is not continuous CPU residency. A profile
also needs fresh-process pinning, exact masks for all TIDs, sufficient active
observations, original CPU-time/wall bounds, finite outputs, stable thread
coverage and the new preregistered acceptance rules. Missing TIDs never silently
become good samples. No new result changes the historical four FAILs.

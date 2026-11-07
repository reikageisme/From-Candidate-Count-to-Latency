# CPU laptop smoke

This runner measures clean same-input A/A only. It does not run PGD, attack
replay or injected masks. The original smoke used two predetermined profiles.
See `prereg/PREREG_LAPTOP_SEG_SMOKE_20261107.md` and the immutable tagged lock.

Inputs/weights were extracted without changes from the previously verified
confirmation ZIP into a new results directory. PT files stay outside Git;
the package receipt and lock supply byte identities. Runtime differences from
the rented host are recorded rather than treated as bitwise model replay.

Before starting, require user idle declaration and AC power. Tag must resolve
to the reviewed source/lock commit. Do not run other assistant tasks while the
campaign is active. Parent waits on each own worker without progress reads;
output logs are inspected after campaign completion. Startup60s and between-
profile60s rests are part of the locked campaign. No repeat-until-pass loop.

The original smoke is CLOSED. Its code and lock are preserved at tag
`prereg-laptop-seg-smoke-20261107` (9cafdd8). Current source additionally supports
the separate, UNRUN A/A20 protocol; the old lock correctly rejects changed
current source. Do not run the old smoke command using current source.

Original command, for provenance only:

```powershell
python sponge-sim/studies/laptop_seg/run.py --lock sponge-sim/studies/laptop_seg/lock.json --run-dir sponge-sim/results/laptop_seg_20261107/smoke_01 --tag prereg-laptop-seg-smoke-20261107 --commit <tag-commit> --user-idle "user confirms AC and idle"
```

Do not run the example as a shortcut around a pending idle confirmation.
After completion, analyze each profile once with `analyze.py <profile-dir>`;
summary output uses exclusive creation. Aborted/timeout/failed runs remain.
Smoke with two images cannot validate a population CI, full-study MDE, an
attack slowdown or DoS. A positive smoke gate is feasibility only.

## Next controls-only campaign, not started

`PREREG_LAPTOP_AA20_20261107.md` and `lock_aa20.json` specify one P1 session,
20 clean images,22references/max2flags and both forward/total MDE<=1%.
Full control approval and its own tag are pending. Once approved and tagged,
the concrete command is the following, with the actual new tag commit:

```powershell
python sponge-sim/studies/laptop_seg/run.py --lock sponge-sim/studies/laptop_seg/lock_aa20.json --run-dir sponge-sim/results/laptop_seg_20261107/aa20_01 --tag prereg-laptop-aa20-20261107 --commit <new-tag-commit> --user-idle "user confirms AC and idle"
```

This is one fixed session, not repeat-until-pass. Current analysis writes
`controls_summary.json` for this protocol; smoke summaries/raw remain unchanged.

Power record: configuredACBestPerformance was already selected; reapplying
that SAME selection succeeded but did not change effective-overlay readback.
Powercfg baseBalanced, maximumAC100%, boost/maxfrequency settings are saved.
No thermal limits or protection were disabled. Settings remain unchanged
through the locked smoke; later changes need a separate protocol/amendment.
Microsoft documents the configured mode as a user vote that other signals
may override: [PowerSetUserConfiguredACPowerMode](https://learn.microsoft.com/en-us/windows/win32/api/powrprof/nf-powrprof-powersetuserconfiguredacpowermode).

# CPU laptop smoke

This new runner measures clean same-input A/A only, under two predetermined
profiles. It does not run PGD, attack replay, injected masks or a full study.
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

Example (replace the commit with the actual prereg tag commit):

```powershell
python sponge-sim/studies/laptop_seg/run.py --lock sponge-sim/studies/laptop_seg/lock.json --run-dir sponge-sim/results/laptop_seg_20261107/smoke_01 --tag prereg-laptop-seg-smoke-20261107 --commit <tag-commit> --user-idle "user confirms AC and idle"
```

Do not run the example as a shortcut around a pending idle confirmation.
After completion, analyze each profile once with `analyze.py <profile-dir>`;
summary output uses exclusive creation. Aborted/timeout/failed runs remain.
Smoke with two images cannot validate a population CI, full-study MDE, an
attack slowdown or DoS. A positive smoke gate is feasibility only.

Power record: configuredACBestPerformance was already selected; reapplying
that SAME selection succeeded but did not change effective-overlay readback.
Powercfg baseBalanced, maximumAC100%, boost/maxfrequency settings are saved.
No thermal limits or protection were disabled. Settings remain unchanged
through the locked smoke; later changes need a separate protocol/amendment.
Microsoft documents the configured mode as a user vote that other signals
may override: [PowerSetUserConfiguredACPowerMode](https://learn.microsoft.com/en-us/windows/win32/api/powrprof/nf-powrprof-powersetuserconfiguredacpowermode).

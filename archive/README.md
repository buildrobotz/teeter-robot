# Archive

Earlier designs, kept for reference. Nothing here is maintained, and the website does not use it.

| Folder | What | Why it is here |
|---|---|---|
| `clamshell/` | The first body: a two-part core round the motor, a bolted mast and a battery tray (`clamshell.py`, `mechanical.md`, `out/`), and the wiring drawing with board positions on that body (`wiring.svg`) | Printed once; too hard to print well. `sim.py` still runs on this body's numbers, kept in `../out/model.json`, `../out/body.stl` and `../out/wheels.stl`. |
| `flat/` | The second body: two flat plates on six bolts (`flat.py`, `out/`) | Printed once; the motor sizes were off and the long bolts were hard to find. |
| `wheel-sensor/` | An optional IR wheel sensor that counts wheel turns so the robot holds its position | Designed for the clamshell body, which had a clip for it. The snap body has no mount. The firmware still reads the sensor on GPIO 34 if one is plugged in; `sim.py` simulates it as case B. The mechanical half is in `clamshell/mechanical.md`. |

Both scripts still run from the repository root (`python archive/clamshell/clamshell.py --no-render`), using
`cadlib.py`, and write into their own `out/` folders.

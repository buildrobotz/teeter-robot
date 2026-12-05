---
slug: build
order: 1
nav: Build
title: Part 1: build the robot
lede: From a parts list to a wired robot whose motor turns both ways. Print, snap together, wire, power up, motor test.
fact: cost = README.md: \*\*about (\$\d+)\*\*
fact: charger = README.md: An (\S+ V \S+ A Li-ion charger) is about
fact: charger_cost = README.md: charger is about (\$\d+) more
fact: cells = docs/electronics.md: Each cell, out of the holder \| [^|]* \| ([^|]+?)\.? \|
fact: plate = docs/snap.md: the plate is\s+([\d.]+ mm) thick
fact: jb = docs/electronics.md: before it goes on the robot: (.+?); VB to GND never
fact: short = docs/electronics.md: \*\*Under (\d+ \S+): a short
fact: buck = docs/electronics.md: then \*\*([\d.]+ ± [\d.]+ V)\*\*
fact: motor_a = docs/electronics.md: MOTOR-A: (\d+ V) \(
fact: v33 = docs/electronics.md: \| 6 \|[^\n]*?\| 5V: [\d.]+ V\. 3V3: ([\d.]+ ± [\d.]+ V)\.
fact: v5 = docs/electronics.md: \| 6 \|[^\n]*?\| 5V: ([\d.]+ V)\.
fact: run_ms = firmware/teeter_motor_test/teeter_motor_test.ino: RUN_MS = (\d+)
---
You need a 3D printer (any bed, PLA), a soldering iron, a multimeter and a computer with a USB port. The parts cost about {{cost}}.

Each step has one thing to do and one check. Do not start the next step until the check passes.

## Buy the parts

Order everything on this list. The prices are pack prices, so check them. The cells must be a matched pair of genuine high-drain 18650s. Add a {{charger}} if you have none: about {{charger_cost}}.

[[table README.md | Parts]]

**Check:** measure each cell with a meter: {{cells}}.

**If it does not work:** do not use that cell. See [battery safety](electronics.html#battery-safety-and-charging).

## Print the cheek and try it on the motor

![The three prints on the bed: spine, cheek (pegs up), two rungs and the shelf](out/snap/render_snap.png@1100,900,2200,1800)

Print `cheek.stl` first: PLA, 0.2 mm layers, 4 walls, 30 % infill, no supports, no brim. It takes about 9 minutes. Push it onto each face of the gearbox in turn, then push a wheel onto the shaft.

[[stl out/snap/print/cheek.stl]]

**Check:** the two pegs go into the motor's holes with light pressure, and the wheel turns without rubbing the {{plate}} plate.

**If it does not work:** measure your motor and change the MEASURE block in `snap.py`, as in [try the cheek](body.html#before-you-print-the-rest-try-the-cheek).

## Print the spine, rungs and shelf

Print the other two files with the same settings. Each lies flat as it comes out of the file.

[[stl out/snap/print/spine.stl out/snap/print/rungs_shelf.stl]]

**Check:** push a rung into one of the spine's tall slots. Its latch clicks, and squeezing the latch arm lets it out again.

**If it does not work:** see [what you print](body.html#what-you-print).

## Fit the motor plug

Solder a red and a black lead and the 100 nF capacitor C3 to the two motor tabs. Crimp the motor half of the K1 plug onto the leads.

**Check:** the meter on ohms across the K1 plug reads a few ohms: the motor winding.

**If it does not work:** see the [wire list](electronics.html#wire-list), wires W22 and W23.

## Snap the body together

![Exploded: cheek, motor with the rungs and shelf, spine, boards](out/snap/render_snap.png@0,900,1100,1800)

Push both rungs into the spine and slide in the shelf. Lay the motor on the spine, then push the cheek on from the other side until the rungs click through it. Push a wheel onto each end of the shaft. The full order is in [put it together](body.html#put-it-together).

**Check:** spin each wheel by hand. Nothing touches.

**If it does not work:** see [put it together](body.html#put-it-together).

## Build the junction board

Build the small board JB that carries the battery-sense divider and the power plug, on scrap perfboard: [build the junction board](electronics.html#build-the-junction-board).

**Check:** before it goes on the robot, measure it on ohms: {{jb}}.

**If it does not work:** look for a solder bridge between rows.

## Fix the boards on

![The ESP32 and IMU side of the spine](out/snap/render_snap.png@1100,0,2200,900)

Tie the ESP32 to its four pads with two zip ties, USB pointing forward. Push the IMU onto its two pegs and put one tie across it. Strap the battery case to the other face of the spine. Stick the BMS, fuse, switch, JB, MX1508 and Mini360 to the front of the battery case with foam tape. No cells yet.

**Check:** hold the robot upright and turn the wheels by hand: no board or wire touches a wheel.

**If it does not work:** see [where the boards go](electronics.html#where-the-boards-go).

## Wire it

Print the one-page wiring sheet and wire one connection at a time, ticking each off. Leave K1 (motor) and K2 (power) unplugged, and leave the jumpers off the ESP32 for now.

[[download docs/wiring_page.pdf | Wiring sheet (PDF)]]

[[svg docs/wiring_page.svg | Every connection on one page]]

**Check:** meter on ohms across the robot side of K2: the reading climbs and settles in the kΩ range or higher. Under {{short}} is a short: find it.

**If it does not work:** see the [full wire list](electronics.html#wire-list) and the [schematic](electronics.html#how-it-works-block-diagram-in-words).

## Power it up and set the buck

Read [battery safety](electronics.html#battery-safety-and-charging) first. Fit the cells, wire the BMS B-, then BM, then B+. Plug K2 and switch on, with the Mini360 output still off the ESP32: it ships set to a random voltage that can kill one. Turn its pot until the output is right.

**Check:** the Mini360 output reads {{buck}}, and the MX1508 MOTOR-A pads read {{motor_a}}.

**If it does not work:** follow the [power-up checklist](electronics.html#power-up-checklist), which has a reading for each connection.

## Connect the ESP32

Switch off. Push the Mini360 output (W15, W16), the battery-sense jumper (W17), the two motor-driver jumpers (W18, W19) and the four IMU jumpers (W24-W27) onto the ESP32. Leave USB unplugged and the motor unplugged at K1. Switch on.

**Check:** the ESP32's 5V pin reads {{v5}} and its 3V3 pin reads {{v33}}.

**If it does not work:** switch off at once and check W15 and W16 against the [power-up checklist](electronics.html#power-up-checklist), step 6.

## Install the Arduino tools

Install [arduino-cli](https://arduino.github.io/arduino-cli/latest/installation/), then the ESP32 board package:

```bash
arduino-cli core update-index --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core install esp32:esp32 --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
```

The Arduino IDE works too: board "ESP32 Dev Module".

**Check:** `arduino-cli core list` shows `esp32:esp32`.

**If it does not work:** see the [arduino-cli documentation](https://arduino.github.io/arduino-cli/latest/).

## Run the motor test

Switch off and plug in K1. Hold the robot with its wheels off the ground, and switch on. Plug in USB with the battery on only if your board passed the [diode check](electronics.html#esp32-pin-map). From the top of the repository:

```bash
arduino-cli compile -b esp32:esp32:esp32 firmware/teeter_motor_test
arduino-cli upload  -b esp32:esp32:esp32 -p /dev/cu.usbserial-XXXX firmware/teeter_motor_test
arduino-cli monitor -p /dev/cu.usbserial-XXXX -c baudrate=115200
```

[[file firmware/teeter_motor_test/teeter_motor_test.ino | teeter_motor_test.ino on GitHub]]

It starts 3 s after reset. Press EN on the ESP32 to run it again.

**Check:** the wheels turn one way for {{run_ms}} ms, stop, then turn the other way for {{run_ms}} ms, with no reset messages on the serial monitor. Note which way they turned first: forward means the top of the tyre moves towards the robot's front.

**If it does not work:** nothing turns: check the switch, MX1508 power, IN1 on GPIO 25, IN2 on GPIO 26 and the motor on MOTOR-A. See [troubleshooting](electronics.html#troubleshooting).

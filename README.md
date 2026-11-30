# Single-Axis Gimbal / Balancing Platform

A single-axis stabilized platform that keeps itself level with respect to gravity, built around an
**STM32F103C8T6** ("Blue Pill"), a geared DC motor and an **MPU-6050-class IMU**.
The project covers the full mechatronic chain: mechanics, embedded firmware, cascaded control,
a live PC GUI and a validated **MATLAB/Simulink** model.

Final project for the *Advanced Microcontrollers* course, Mechatronics Engineering, Pamukkale University.

> 🇹🇷 Turkish documentation: [README_TR.md](README_TR.md)

<p align="center">
  <img src="docs/images/side_view_motor.jpg" width="49%" alt="Side view, motor side">
  <img src="docs/images/side_view_pot.jpg" width="49%" alt="Side view, potentiometer side">
</p>

## Balancing in action

The base is tilted by hand while the cascaded controller keeps the platform level with respect to gravity.
The animation is replayed from a real 100 Hz recording (`veri/20261129_214404_kaskad_bozucu.csv`);
the dashed red line shows where the platform would be without control.

![Balancing animation](docs/images/balance.gif)

Regenerate it with `python araclar\denge_gif.py`.

## The build

<p align="center">
  <img src="docs/images/top_view.jpg" width="45%" alt="Top view: IMU on the platform, motor, breadboard wiring, STM32 and TB6612">
</p>

Top view: IMU on the 3D-printed platform, geared motor (bottom), potentiometer (top end of the shaft),
limit switches under the platform edges, STM32 + TB6612FNG + LM2596 and the breadboard wiring hub.

### PC GUI

![GUI](rapor/sekiller/gui_ekran.png)

## Highlights

- **1 kHz control loop** (TIM2 interrupt): complementary filter, single PID or **cascaded PID**
  (outer P on angle, inner PI on angular rate), anti-windup, derivative on measurement, integral separation,
  direction-dependent deadband compensation.
- **Sensor fusion and cross-checking:** IMU measures the absolute angle (gravity), a 10 kΩ potentiometer
  measures the angle relative to the base; the two are cross-validated while the motor runs.
- **Error-coded state machine:** `CALIB → READY → RUN / THRESHOLD / MANUAL`, `ERROR` with 8 error codes
  (limit switches, angle limit, IMU timeout, implausible acceleration, cross-check failure,
  motion during calibration, pot disconnected / motor stalled).
- **Robustness:** IWDG watchdog (~1 s), tuned NVIC priorities, UART RX via **DMA + IDLE interrupt** into a
  ring buffer, non-blocking DMA TX, parameters stored in internal **Flash** with CRC32.
- **Limit switches as end stops:** at ±36.8° the controller stops pushing towards that end instead of faulting.
- **Stand-alone operation:** on power-up the board calibrates for 1 s and starts balancing — no PC required.
- **Python GUI:** live plots (100 Hz data), start/stop, mode selection, parameter tuning, CSV logging, emergency stop.
- **MATLAB/Simulink:** motor identification from open-loop pulses (gain, time constant, stick-slip friction,
  dead time, gear backlash), closed-loop model validated against experiments, P / PD / PID / cascade comparison.

## Results

| Test | Single PID | Cascaded PID |
|---|---|---|
| 10° step — settling time | 510 ms | **260 ms** |
| 10° step — overshoot | 1 % | 3 % |
| Hand-shaken base — RMS error | 1.00° | **0.67°** |
| Hand-shaken base — max error | 5.7° | **4.2°** |

Simulation vs. experiment (cascade): disturbance RMS 0.64° vs 0.67°, step settling 264 ms vs 260 ms.
The model shows the ~10° gear/coupling backlash is the dominant limitation; removing it would improve
1 Hz disturbance rejection by about 3×. Details: [`rapor/Test_Sonuclari.md`](rapor/Test_Sonuclari.md),
[`matlab/sonuclar.md`](matlab/sonuclar.md).

## Hardware

| Part | Details |
|---|---|
| MCU | STM32F103C8T6 Blue Pill, 8 MHz HSE → 72 MHz |
| Motor | 12 V, 130 rpm geared DC motor (no encoder) |
| Driver | TB6612FNG (channel A), 20 kHz PWM |
| IMU | GY-521 board (MPU-6500-compatible die, WHO_AM_I = 0x70), I2C 400 kHz + DMA |
| Position | 10 kΩ potentiometer on the opposite shaft end, ADC + DMA |
| Limit switches | 2× KW12 micro switches at ±36.8° |
| Programming | USB-TTL adapter + STM32 UART bootloader (no ST-Link) |
| Power | 12 V 2 A adapter, LM2596 → 5 V |
| Mechanics | 3D-printed LW-PLA platform (126 × 50 mm) on an MDF base |

### Pin map

| Function | Pin |
|---|---|
| Motor PWM | PA8 (TIM1_CH1) |
| Motor AIN1 / AIN2 / STBY | PB12 / PB13 / PB14 |
| IMU SCL / SDA / INT | PB6 / PB7 / PB5 |
| Potentiometer | PA0 (ADC1_IN0) |
| Front / rear limit switch | PB0 / PB1 (internal pull-up, active low) |
| UART TX / RX | PA9 / PA10 (USART1, 115200 8N1) |
| Status LED | PC13 |

## Repository layout

| Folder | Contents |
|---|---|
| [`Gimbal_FW/`](Gimbal_FW) | STM32CubeMX (`.ioc`) + STM32CubeIDE project. Own code in `Core/Src`, `Core/Inc` |
| [`araclar/`](araclar) | PC scripts: build, flash over UART, serial I/O, test recording, step-response analysis |
| [`gui/`](gui) | Python (tkinter + matplotlib + pyserial) live GUI |
| [`matlab/`](matlab) | Motor identification, Simulink model, simulations and figures |
| [`veri/`](veri) | Recorded test data (CSV) and plots |
| [`rapor/`](rapor) | Presentation, test results, problem log, figure and document generators |
| [`docs/images/`](docs/images) | Photos of the build and the balancing animation used in this README |

### Firmware modules (`Gimbal_FW/Core/Src`)

| File | Purpose |
|---|---|
| `main.c` | Initialization, UART command parser, telemetry |
| `control.c` | 1 kHz loop: filter, single / cascaded PID, safety checks, state machine |
| `mpu6050.c` | IMU driver (I2C + DMA, bus recovery for the F1 I2C BUSY erratum) |
| `motor.c` | TB6612FNG driver |
| `params.c` | Flash parameter storage (page 0x0800FC00, magic + version + CRC32) |

## Getting started

**Build** (STM32CubeIDE headless build):

```powershell
.\araclar\derle.ps1
```

**Flash** over the UART bootloader: set BOOT0 = 1, press reset, then

```powershell
.\araclar\flash_uart.ps1
```

Set BOOT0 back to 0 and press reset for normal (stand-alone) operation.

**GUI:**

```powershell
python -m pip install -r gui\requirements.txt
python gui\gimbal_gui.py
```

**Record and analyze a test:**

```powershell
.\araclar\kayit.ps1 -Ad "cascade_step10" -Plan "0.5:ref 10","3.5:ref 0" -Sure 6
python araclar\analiz.py veri\<file>.csv
```

**MATLAB (R2025b):** in `matlab/`, run `motor_tanilama.m`, `gimbal_parametreler.m`,
`gimbal_model_olustur.m`, then `simulasyonlar.m`.

## Serial commands (115200 8N1)

| Command | Meaning |
|---|---|
| `go` / `s` | Start / stop control |
| `clr` | Clear error and recalibrate |
| `ref <deg>` | Target angle w.r.t. gravity (±45°) |
| `mod 0` / `mod 1` | Single PID / cascaded PID |
| `kp ki kd is db` | Single PID gains, integral separation, error deadband |
| `kpo wm kpi kii` | Cascade: outer gain, rate limit, inner PI gains |
| `dp dn um` | Deadband compensation (+ / −) and output limit (‰) |
| `as <deg>` | Software angle limit (default 40°) |
| `oto 0/1` | Auto-start after calibration off / on |
| `e+` / `e-` | Measure motor break-away threshold automatically |
| `f<n>` / `r<n>` | Run motor forward / reverse at n % for 2 s |
| `kaydet` / `yukle` / `fabrika` / `sil` | Save to Flash / load / factory defaults / erase |
| `h` | Error counters and communication statistics |
| `bekci_test` | Deliberately hang to demonstrate the watchdog reset |
| `p` | Print parameters |
| `t0` / `t1` / `t2` | Telemetry off / readable 20 Hz / CSV 100 Hz |

Error codes: 1 front switch, 2 rear switch, 3 angle limit, 4 no IMU data, 5 implausible acceleration,
6 cross-check failure, 7 motion during calibration, 8 pot disconnected / motor stalled.

## Notes

- Identifiers, comments and most documents are in Turkish (course language).
- `Gimbal_FW/Drivers` contains ST's HAL and CMSIS, distributed under their own licenses.

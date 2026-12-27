# Lobbrish — 4-Bit Synchronous Up/Down Counter ASIC (`counter_4bit` — SCL `OS0400`)

[![CI](https://github.com/Niranjan586/lobbrish-counter-asic-scl08u/actions/workflows/rtl-sim.yml/badge.svg)](https://github.com/Niranjan586/lobbrish-counter-asic-scl08u/actions/workflows/rtl-sim.yml)
![Technology](https://img.shields.io/badge/Foundry-SCL%200.8%C2%B5m%20CP8D-1b365d)
![Die Size](https://img.shields.io/badge/Die%20Size-2mm%20%C3%97%202mm%20(16--Pad%20Frame)-0f766e)
![DRC](https://img.shields.io/badge/KLayout%20DRC-0%20Violations-16a34a)
![LVS](https://img.shields.io/badge/Full--Chip%20LVS-Netlists%20Match-16a34a)
![STA](https://img.shields.io/badge/OpenSTA-fmax%20101.7MHz%20%7C%20WNS%200.00ns-2563eb)
![License](https://img.shields.io/badge/License-MIT-blue)

A **4-bit synchronous up/down binary counter ASIC** (**Lobbrish**, `counter_4bit`) with active-low asynchronous reset, synchronous enable, and combinational terminal count (`tc`), designed from **Verilog RTL → Icarus Verilog Verification → OpenLane/OpenROAD P&R → KLayout 16-pad 2 × 2 mm integration & physical signoff** on the **Semi-Conductor Laboratory (SCL) 0.8 µm CMOS Open-Source Digital PDK (`scl_cp8d`)** for the **eChipHub–SCL MPW Shuttle Program-I (`OS0400`)**.

---

## Key Highlights

- **Clean Synchronous Architecture (`5.0 V`, `10 MHz` nominal, `101.70 MHz` `f_max`)**:
  - Active-low asynchronous reset (`rst_n`), synchronous count enable (`en`), bidirectional control (`up_dn`), 4-bit registered output (`q[3:0]`), and combinational terminal count (`tc = rst_n & en & ((up_dn & (&q)) | (~up_dn & (~|q)))`).
  - Zero-skew CTS clock tree (`INVR00` buffers, `0.89 ns` latency, `0.00 ns` skew).
  - Alternating-row (`14`-row) floorplan eliminating Metal1/Metal2 routing congestion on the 2-metal stack.
- **Full Silicon Signoff (`OS0400`)**:
  - **Core**: `32` synthesized cells (`4× DFCL11`, `28` combinational gates) + CTS buffers (`35` total active logic/CTS cells) + `132` filler cells (`FILLER1`–`FILLER6`), `700 × 700 µm` core (`0.49 mm²`) inside `1.0 × 1.0 mm` macro.
  - **Full Chip**: `2000 × 2000 µm` (`2.0 mm × 2.0 mm`, `4.00 mm²`), `16` bond pads (`frame2mmx2mm`: `4× SPAD00`, `5× OTPD01`, `2× PVDD01`, `2× PVSS01`, `3× NC`), `OS0400_SN` at `(60, 140) µm` beside `OS_SCL_logo`.
  - **DRC & LVS**: `0` DRC violations (`OS0400_counter_05122026_v0_drc.txt` & `counter_4bit_drc.txt`); full-chip LVS `Congratulations! Netlists match.`
  - **Timing & Power (OpenSTA 2.4.0, 100 ns period, 5.0 V)**: Setup slack `+90.17 ns` (`9.19 ns` max arrival), Hold slack `+3.41 ns`, WNS/TNS `0.00 ns`, core power `314 µW` (`11.8 nW` leakage).
  - **Verification**: All `6` functional checks (async reset, idle hold, UP wrap + `tc`, pause, DOWN wrap + `tc`, mid-operation reset) passed with `0` errors across RTL, gate-level, and post-layout SDF simulations (`3000 ns @ 10 MHz`).

---

## Visual Results & Layout

### 1. Architecture & Block Diagram (`OS0400`)
<p align="center">
  <img src="assets/01_architecture_diagram.png" width="90%" alt="OS0400 Lobbrish Architecture Diagram"/>
</p>

### 2. Full-Chip GDSII Layout (`2.0 × 2.0 mm`, Top Cell `OS0400`)
<p align="center">
  <img src="assets/02_chip_full_layout_annotated.png" width="49%" alt="Annotated Full Chip GDSII Layout"/>
  <img src="assets/03_klayout_layout_view.png" width="49%" alt="KLayout Full Chip Layout View"/>
</p>

### 3. Full-Chip LVS Verification & Post-Layout SDF Waveform
<p align="center">
  <img src="assets/04_lvs_verification.png" width="90%" alt="KLayout LVS Verification"/>
</p>
<p align="center">
  <img src="assets/05_postlayout_waveform.png" width="92%" alt="Post-Layout Waveform"/>
</p>

---

## Pad Ring Summary (`frame2mmx2mm`, 16 Bond Pads)

| Side | Pad(s) | Signal | Pad Cell | Direction |
|---|---|---|---|---|
| West | `PAD12`, `PAD11` | `clk`, `q[0]` | `SPAD00`, `OTPD01` | In, Out |
| North | `PAD10`, `PAD9`, `PAD8`, `PAD7` | `rst_n`, `q[1]`, `en`, `NC` | `SPAD00`, `OTPD01`, `SPAD00`, `NC` | In, Out, In, — |
| East | `PAD6`, `PAD5` | `up_dn`, `tc` | `SPAD00`, `OTPD01` | In, Out |
| South | `PAD4`, `PAD3`, `PAD2`, `PAD1` | `NC`, `q[3]`, `NC`, `q[2]` | `NC`, `OTPD01`, `NC`, `OTPD01` | —, Out, —, Out |
| Power | `2× PVDD01`, `2× PVSS01` | `5.0 V VDD`, `0.0 V GROUND` | Power | Supply |

---

## Repository Structure

```text
lobbrish-counter-asic-scl08u/
├── .github/                  # GitHub Actions RTL simulation + MD5 CI & issue/PR templates
├── assets/                   # Architecture, full-chip layout, LVS verification & waveform PNGs
├── docs/                     # OS0400_Lobbrish_Presentation.pptx
├── rtl/
│   └── counter_4bit.v        # Synthesizable Verilog RTL (4-bit up/down counter + tc)
├── tb/
│   ├── tb_counter_4bit.v     # Pre-layout self-checking testbench
│   ├── tb_counter_4bit_post.v# Post-layout SDF back-annotated testbench
│   └── *.source              # Icarus Verilog simulation scripts
├── scripts/
│   ├── openlane/             # config.json, pin_order.cfg & OpenLane/OpenROAD TCL flow scripts
│   └── klayout/              # def2gds.py, integrate_padframe.py, verilog2spice.py
├── layout/                   # Signoff GDSII (OS0400_counter_05122026_v0.gds) & MD5 reports
└── reports/                  # Yosys synthesis, OpenSTA timing, DRC/LVS, and simulation logs
```

---

## Quick Start (How to Use This Repo)

### 1. Run RTL Simulation (Icarus Verilog)
```bash
# Prerequisites: sudo apt install iverilog
mkdir -p /tmp/lobbrish_sim
iverilog -g2001 -Wall -o /tmp/lobbrish_sim/sim.vvp rtl/counter_4bit.v tb/tb_counter_4bit.v
cd /tmp/lobbrish_sim && vvp sim.vvp
```
Expected result: `PASS: All 4-bit counter pre-layout checks passed!`.

### 2. Verify Signoff GDSII MD5 Checksum
```bash
cd layout && md5sum -c OS0400_counter_05122026_v0_md5.txt
```
Expected result: `OS0400_counter_05122026_v0.gds: OK` (`31679a89db2d6f671139fe0b269bbca4`).

### 3. Open Signoff GDSII in KLayout
```bash
klayout layout/OS0400_counter_05122026_v0.gds
```

---

## Signoff Summary

| Metric | Value |
|---|---|
| Foundry / PDK | SCL 0.8 µm CMOS (`scl_cp8d`, 2-Metal, 5.0 V) |
| Silicon No. / Top Cell | `OS0400` |
| Total Die Size | `2.0 × 2.0 mm` (`4.00 mm²`, `frame2mmx2mm`) |
| Core Area | `700 × 700 µm` (`0.49 mm²`, 14 alternating rows) |
| Active Cells / Fillers | `32` synthesized (`35` incl. CTS) / `132` fillers |
| OpenSTA Setup / Hold Slack | `+90.17 ns` / `+3.41 ns` (`100 ns` period, WNS/TNS `0.00 ns`) |
| Max Core Frequency (`f_max`) | `101.70 MHz` |
| Core Power | `314 µW` (`11.8 nW` leakage) |
| Full-Chip DRC | `0` violations (`drc.lydrc` v1.1) |
| Full-Chip LVS | `PASS` — Netlists match |
| GDSII MD5 | `31679a89db2d6f671139fe0b269bbca4` |

---

## Author & Acknowledgments

- **Designer**: **Niranjan R** — K.S. Rangasamy College of Technology (Academia, India)
- **Program**: eChipHub–SCL Inaugural MPW Shuttle Program-I (NIELIT / Semi-Conductor Laboratory)

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

# Lobbrish — 4-Bit Synchronous Up/Down Counter ASIC (`counter_4bit` — SCL `OS0400`)

[![CI](https://github.com/Niranjan586/lobbrish-counter-asic-scl08u/actions/workflows/rtl-sim.yml/badge.svg)](https://github.com/Niranjan586/lobbrish-counter-asic-scl08u/actions/workflows/rtl-sim.yml)
![Technology](https://img.shields.io/badge/Foundry-SCL%200.8%C2%B5m%20CP8D-1b365d)
![Die Size](https://img.shields.io/badge/Die%20Size-2mm%20%C3%97%202mm%20(16--Pad%20Frame)-0f766e)
![DRC](https://img.shields.io/badge/KLayout%20DRC-0%20Violations-16a34a)
![LVS](https://img.shields.io/badge/LVS%20%26%20Connectivity-100%25%20Verified-16a34a)
![STA](https://img.shields.io/badge/OpenSTA-fmax%20101.7MHz%20%7C%20WNS%200.00ns-2563eb)
![License](https://img.shields.io/badge/License-MIT-blue)

A **4-bit synchronous up/down binary counter ASIC** (**Lobbrish**, `counter_4bit`) with active-low asynchronous reset, synchronous enable, and combinational terminal count (`tc`), designed from **Verilog RTL → Icarus Verilog Verification → OpenLane/OpenROAD P&R → KLayout 16-pad 2×2 mm integration & physical signoff** on the **Semi-Conductor Laboratory (SCL) 0.8 µm CMOS Open-Source Digital PDK (`scl_cp8d`)**.

---

## Key Highlights

- **Clean Synchronous Architecture (`5.0 V`, `10 MHz` nominal, `101.70 MHz` `f_max`)**:
  - Active-low asynchronous reset (`rst_n`), synchronous count enable (`en`), bidirectional control (`up_dn`), 4-bit registered output (`q[3:0]`), and combinational terminal count (`tc = rst_n & en & ((up_dn & (&q)) | (~up_dn & (~|q)))`).
  - Zero-skew CTS clock tree (`INVR00` buffers, `0.89 ns` latency, `0.00 ns` skew).
  - Alternating-row (`14`-row) floorplan eliminating Metal1/Metal2 routing congestion on the 2-metal stack.
- **Full Silicon Signoff (`OS0400`)**:
  - **Core**: `32` synthesized cells (`4× DFCL11`, `28` combinational gates) + CTS buffers (`35` active logic/CTS cells) + `132` filler cells (`FILLER1`–`FILLER6`), `700 × 700 µm` core (`0.49 mm²`) inside `1.0 × 1.0 mm` macro.
  - **Full Chip**: `2000 × 2000 µm` (`2.0 mm × 2.0 mm`, `4.00 mm²`), `16` bond pads (`frame2mmx2mm`: `4× SPAD00`, `5× OTPD01`, `2× PVDD01`, `2× PVSS01`, `3× NC`), `OS0400_SN` at `(60.0, 140.0) µm` beside `OS_SCL_logo`.
  - **Timing & Simulation**: OpenSTA setup slack `+90.17 ns` (`9.19 ns` max arrival), hold slack `+3.41 ns`, WNS/TNS `0.00 ns`, core power `314 µW` (`11.8 nW` leakage); all `6` functional checks pass across RTL, gate-level, and post-layout SDF simulations (`3000 ns @ 10 MHz`).

---

## Visual Results & Layout

### 1. Full-Chip GDSII Layout (`2.0 × 2.0 mm`, Top Cell `OS0400`)
<p align="center">
  <img src="assets/01_chip_full_layout.png" width="48%" alt="Full Chip GDSII Layout"/>
  <img src="assets/02_os0400_corner_detail.png" width="48%" alt="OS0400 Silicon Number and SCL Logo Corner Detail"/>
</p>

### 2. Core Standard-Cell Placement & OpenSTA / Cell Breakdown
<p align="center">
  <img src="assets/02b_lobbrish_core_cells.png" width="44%" alt="Core Standard Cells & Routing"/>
  <img src="assets/06_timing_and_cell_breakdown.png" width="54%" alt="Lobbrish Synthesis & OpenSTA Breakdown"/>
</p>

### 3. Top-Level Counter Architecture (`counter_4bit`)
<p align="center">
  <img src="assets/01_architecture_diagram.png" width="96%" alt="OS0400 Lobbrish Architecture Diagram"/>
</p>

### 4. Post-Layout SDF Simulation Waveform & Full-Chip LVS Verification
<p align="center">
  <img src="assets/05_postlayout_waveform.png" width="51%" alt="Post-Layout Waveform"/>
  <img src="assets/04_lvs_verification.png" width="47%" alt="KLayout LVS Verification"/>
</p>

---

## Repository Structure

```text
lobbrish-counter-asic-scl08u/
├── .github/                  # GitHub Actions RTL simulation + MD5 CI & issue/PR templates
├── assets/                   # High-resolution layout, architecture, waveform, STA & LVS PNGs
├── docs/                     # Hardware Datasheet (PDF), Presentation (PPTX & PDF)
├── rtl/
│   └── counter_4bit.v        # Synthesizable Verilog RTL (4-bit up/down counter + tc)
├── tb/
│   ├── tb_counter_4bit.v     # Pre-layout self-checking testbench
│   ├── tb_counter_4bit_post.v# Post-layout SDF back-annotated testbench
│   └── *.source              # Icarus Verilog simulation scripts
├── scripts/
│   ├── openlane/             # config.json, pin_order.cfg & OpenLane/OpenROAD TCL flow scripts
│   └── klayout/              # def2gds.py, integrate_padframe.py, verilog2spice.py
├── layout/                   # Signoff & core GDSII (OS0400_counter_05122026_v0.gds, counter_4bit.gds), DRC & MD5
└── reports/                  # Yosys synthesis, OpenSTA timing, DRC/LVS & simulation logs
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

### 2. Inspect Signoff GDSII & Verify Checksum
```bash
cd layout
md5sum -c OS0400_counter_05122026_v0_md5.txt
klayout OS0400_counter_05122026_v0.gds
```

---

## Verification & Signoff Metrics Summary

| Stage / Metric | Verified Result | Artifact |
|---|---|---|
| **Technology / PDK** | SCL 0.8 µm CMOS (`scl_cp8d`, 5.0 V, 2-Metal) | [config.json](scripts/openlane/config.json) |
| **Die / Core Footprint** | `2.00 × 2.00 mm` chip (`700 × 700 µm` core, 14 alt. rows) | [OS0400_counter_05122026_v0.gds](layout/OS0400_counter_05122026_v0.gds) |
| **Pad Ring** | `16` bond pads (`4× SPAD00`, `5× OTPD01`, `2× PVDD01`, `2× PVSS01`, `3× NC`) | [Datasheet](docs/OS0400_Lobbrish_Datasheet.pdf) |
| **Standard Cells** | `32` synth cells (`35` incl. CTS) + `132` fillers | [synthesis_report.txt](reports/synthesis_report.txt) |
| **OpenSTA (`100 ns` ref)** | Setup Slack **`+90.17 ns`**, Hold Slack **`+3.41 ns`**, WNS/TNS **`0.00 ns`** (`f_max` **`101.70 MHz`**) | [timing_report.txt](reports/sta/timing_report.txt) |
| **Pre-Layout / Gate / SDF** | **`6 / 6` checks PASS** (`0` errors, `3000 ns @ 10 MHz`) | [11_postlayout_sdf_sim.log](reports/simulation/11_postlayout_sdf_sim.log) |
| **KLayout DRC / LVS** | Full-chip & core DRC **`0` violations**; full-chip LVS **`Congratulations! Netlists match.`** | [OS0400_lvs_summary.txt](reports/lvs/OS0400_lvs_summary.txt) |

---

## Documentation Package (`docs/`)

- **[Hardware Datasheet (PDF)](docs/OS0400_Lobbrish_Datasheet.pdf)** — Electrical/timing specifications, 16-pad pinout, functional truth table, and verification summary.
- **[Project Presentation (PPTX)](docs/OS0400_Lobbrish_Presentation.pptx)** & **[PDF](docs/OS0400_Lobbrish_Presentation.pdf)** — 5-slide eChipHub–SCL shuttle submission deck with architecture, layout, waveforms, and post-silicon bring-up plan.

---

## Author & Links

**Niranjan R** — K.S. Rangasamy College of Technology, Tiruchengode, Tamil Nadu, India  
*Designed and verified for the eChipHub–SCL Inaugural MPW Shuttle Program-I (MIT License).*

- **GitHub Profile:** [@Niranjan586](https://github.com/Niranjan586)
- **Sister Tape-Out ASIC:** [YosiML UART Temperature Packet Processor & Classifier (`yosiml_top` — SCL `OS0024`)](https://github.com/Niranjan586/yosiml-asic-scl12u)

# Changelog

## v1.0.0-signoff (2026-12-05)
- Completed full RTL-to-GDSII implementation of `counter_4bit` (**Lobbrish**) on the SCL 0.8 µm CMOS open-source PDK (`scl_cp8d`, `frame2mmx2mm` 16-pad frame).
- Integrated official SCL Silicon Number `OS0400` (`OS0400_SN`) at `(60.0, 140.0) µm` beside `OS_SCL_logo` with exact top cell `OS0400`.
- Verified `0` DRC violations (`OS0400_counter_05122026_v0_drc.txt` and `counter_4bit_drc.txt`), clean full-chip LVS match (`OS0400` vs `OS0400.cdl`), and `0.00 ns` WNS/TNS (`+90.17 ns` setup slack, `+3.41 ns` hold slack @ `10 MHz`).
- Verified 6/6 functional checks across pre-layout RTL, gate-level synthesis, and post-layout SDF simulation (`0` errors).
- Added final tape-out GDSII (`OS0400_counter_05122026_v0.gds`), MD5 report, OpenSTA/synthesis reports, and presentation deck.

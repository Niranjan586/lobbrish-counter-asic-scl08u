# Contributing

Contributions, documentation improvements, and additional testbenches are welcome.

1. Fork the repository and create a feature branch (`git checkout -b feat/my-change`).
2. Run the Icarus Verilog simulation and GDSII MD5 checks before opening a pull request:
   ```bash
   mkdir -p /tmp/lobbrish_sim
   iverilog -g2001 -Wall -o /tmp/lobbrish_sim/sim.vvp rtl/counter_4bit.v tb/tb_counter_4bit.v
   cd /tmp/lobbrish_sim && vvp sim.vvp
   ```
3. Open a pull request using the repository PR template.

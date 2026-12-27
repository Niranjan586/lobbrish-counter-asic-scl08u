`timescale 1ns/1ps

module tb_counter_4bit;
    reg        clk;
    reg        rst_n;
    reg        en;
    reg        up_dn;
    wire [3:0] q;
    wire       tc;

    integer errors = 0;
    reg [3:0] expected_q;

    counter_4bit uut (
        .clk   (clk),
        .rst_n (rst_n),
        .en    (en),
        .up_dn (up_dn),
        .q     (q),
        .tc    (tc)
    );

    // 100 ns clock period (10 MHz) matching config.json CLOCK_PERIOD=100
    initial begin
        clk = 1'b0;
        forever #50 clk = ~clk;
    end

    task check_state;
        input [3:0] exp_q;
        input       exp_tc;
        input [8*32-1:0] msg;
        begin
            #15;
            if (q !== exp_q || tc !== exp_tc) begin
                $display("FAIL @ %0t (%0s): got q=%b tc=%b, expected q=%b tc=%b",
                         $time, msg, q, tc, exp_q, exp_tc);
                errors = errors + 1;
            end
        end
    endtask

    integer i;

    initial begin
        $dumpfile("tb_counter_4bit.vcd");
        $dumpvars(0, tb_counter_4bit);

        // 1. Asynchronous reset check
        rst_n = 1'b0;
        en    = 1'b0;
        up_dn = 1'b1;
        expected_q = 4'd0;
        #20;
        check_state(4'd0, 1'b0, "async reset");

        // Release reset before first posedge
        @(negedge clk);
        rst_n = 1'b1;
        check_state(4'd0, 1'b0, "reset released, en=0");

        // 2. Hold when en=0 across clock edges
        repeat (2) @(posedge clk);
        check_state(4'd0, 1'b0, "hold while en=0");

        // 3. Count UP from 0 through 15 and wrap around to 0
        @(negedge clk);
        en    = 1'b1;
        up_dn = 1'b1;
        for (i = 0; i < 18; i = i + 1) begin
            @(posedge clk);
            expected_q = (expected_q + 4'd1) & 4'hF;
            check_state(expected_q, (expected_q == 4'hF) ? 1'b1 : 1'b0, "count up");
        end

        // 4. Pause mid-count (expected_q == 2)
        @(negedge clk);
        en = 1'b0;
        check_state(expected_q, 1'b0, "pause en=0");
        repeat (3) @(posedge clk);
        check_state(expected_q, 1'b0, "hold mid-count");

        // 5. Count DOWN from 2 through 0, wrap to 15, and continue down
        @(negedge clk);
        en    = 1'b1;
        up_dn = 1'b0;
        for (i = 0; i < 6; i = i + 1) begin
            @(posedge clk);
            expected_q = (expected_q - 4'd1) & 4'hF;
            check_state(expected_q, (expected_q == 4'h0) ? 1'b1 : 1'b0, "count down");
        end

        // 6. Mid-operation asynchronous reset
        #15;
        rst_n = 1'b0;
        #5;
        check_state(4'd0, 1'b0, "mid-op async reset");

        if (errors == 0) begin
            $display("PASS: All 4-bit counter pre-layout checks passed!");
        end else begin
            $display("FAIL: %0d error(s) detected.", errors);
            $fatal(1);
        end
        $finish;
    end
    initial begin
        $sdf_annotate("../../runs/RUN/results/sta/counter_4bit_rt.sdf", uut);
    end
endmodule

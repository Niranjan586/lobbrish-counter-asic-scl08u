`timescale 1ns/1ps

// 4-bit Synchronous Up/Down Counter with Active-Low Asynchronous Reset,
// Synchronous Enable, and Combinational Terminal Count (tc)
module counter_4bit (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       en,
    input  wire       up_dn,
    output reg  [3:0] q,
    output wire       tc
);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            q <= 4'b0000;
        end else if (en) begin
            if (up_dn)
                q <= q + 4'd1;
            else
                q <= q - 4'd1;
        end
    end

    assign tc = rst_n & en & ((up_dn & (&q)) | (~up_dn & (~|q)));

endmodule

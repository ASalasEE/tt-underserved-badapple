#define GPIO_ADDR 0x40000000

.globl _start
_start:
    li   x1, 0x00001000

next_run:
    lbu  x2, 0(x1)
    addi x1, x1, 1
    beqz x2, done

emit_byte:
    .irp bit, 0, 1, 2, 3, 4, 5, 6, 7
        lbu  x3, 0(x1)
        srli x3, x3, \bit
        slli x2, x2, 8
        andi x3, x3, 1
        or   x2, x2, x3
        li   x3, GPIO_ADDR
        sb   x2, 0(x3)
        srli x2, x2, 8
    .endr

    addi x2, x2, -1
    bnez x2, emit_byte
    addi x1, x1, 1
    j    next_run

done:
    li   x3, GPIO_ADDR
    li   x2, 4               # Enciende gpio2 (bit 2 = 0x04) para avisar al testbench
    sb   x2, 0(x3)
halt:
    j    halt

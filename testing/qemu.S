// Linux/Xtensa user-mode smoke harness. No ESP32 peripherals.
.global _start
_start:
    call8 run
    mov a6, a10
    movi a2, 118
    syscall
    ill

---
name: stm32f1-debug
description: 调试 STM32F103 启动失败、HardFault、中断/DMA/外设异常和 FreeRTOS 卡死。使用 VS Code Cortex-Debug、OpenOCD、GDB、寄存器和调用栈定位问题，区分固件、连接与板级故障。
license: MIT
---

# STM32F1 调试

1. 确认芯片型号、带符号 ELF、源码与构建配置一致；ELF 与烧录固件不匹配时断点和行号都会错。
2. 需要板端证据时按[GDB 与 OpenOCD](references/gdb.md)启动调试（也可用 CubeCLT 的 ST-LINK GDB server）；只做静态分析时不必连硬件。
3. 按现象选资料：
   - 上电即死、HardFault、复位循环：[启动与异常](references/faults.md)。
   - 串口/I2C/SPI/ADC/DMA 数据异常、RTOS 卡死：[外设与 RTOS](references/peripherals-rtos.md)。
4. 先记录事实（PC、LR、SP、CFSR、外设寄存器），再提一个可验证的假设；每次只改一个变量。
5. 保留故障现场时不要先复位，也不要 `load`。
6. 修复后重新构建、重新烧录、按原触发条件复现验证。

完成标准：给出根因证据（寄存器/调用栈/日志）、改动内容、验证结果。没有硬件时只做静态分析，不声称板端已修复。
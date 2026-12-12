---
name: stm32f1-flash
description: 用 STM32CubeProgrammer 或 OpenOCD 向 STM32F103C8T6 下载 ELF/HEX/BIN，识别 ST-Link、目标型号与地址，完成校验和复位启动。用于烧录、固件更新、SWD 连接失败和下载校验错误。
license: MIT
---

# STM32F1 烧录

1. 明确目标板、芯片型号、固件文件、探针序列号；多探针时按序列号选，不能取第一个。
2. 接线：ST-Link 的 SWDIO→PA13、SWCLK→PA14、GND→GND、3.3V→3.3V（只接一个电源，不要同时接 USB 供电和 ST-Link 5V）。
3. BOOT0 跳线接 0（从 Flash 启动），否则复位后进不了应用。
4. 按[下载步骤](references/program.md)枚举探针、连接、下载、校验、复位。
5. 连不上按[连接与恢复](references/recovery.md)逐级降速、复位连接、查读保护。
6. 读保护解除、全片擦除、选项字节修改属于破坏性操作，先说明影响并取得确认。

完成标准：目标系列/容量与预期相符、文件与地址正确、下载校验成功并复位。把烧录器报告和板端观测分开：只有实际看到 LED/串口等行为后才说功能已观察；无硬件时明确未烧录。芯片系列 ID 不一定能证明完整料号。
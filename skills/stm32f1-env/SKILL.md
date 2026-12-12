---
name: stm32f1-env
description: 定位并校验 STM32F103C8T6 的开发环境，包括 STM32CubeMX、arm-none-eabi-gcc、CMake/Ninja 或 Make、OpenOCD、STM32CubeProgrammer 与 VS Code 扩展。用于环境缺失、版本不匹配、PATH 或调试器连不上的排查。
license: MIT
---

# STM32F1 环境

只处理 STM32F103 系列（基准 C8T6：Cortex-M3、72 MHz、64 KiB Flash、20 KiB SRAM、LQFP48）。F1 使用传统 CubeMX（`.ioc`）+ HAL1，不要套用 C5 的 CubeMX2、`.ioc2` 或 HAL2。

1. 确认芯片完整型号、板卡（常见 Blue Pill）、HSE 晶振频率（多为 8 MHz）与下载器（ST-Link V2）。
2. 按[工具定位](references/tools.md)逐项检查命令是否可执行，记录**实际路径与版本**；不要凭默认安装目录假设存在。
3. 按[VS Code 配置](references/vscode.md)检查扩展、IntelliSense 与调试器路径。
4. 缺什么补什么：CubeMX 只负责生成代码，编译靠 arm-none-eabi-gcc + CMake/Ninja（或 make），烧录靠 CubeProgrammer 或 OpenOCD，调试可用 OpenOCD 或 CubeCLT 自带的 ST-LINK GDB server。
- 只有简单 GPIO 闪灯且 CubeMX 未安装时，可转到 project 技能的裸机模板，不把 CubeMX 安装设为前置条件。macOS 上区分 USB 枚举与进程访问：`ioreg` 能看到 ST-Link 而普通 `st-info --probe` 显示 0 个探针时，按当前权限策略重试只读探测，不要直接判定调试器未连接。
5. 只报告实际查到的版本和缺失项；未安装的工具明确说明，不虚构版本号或路径。

环境合格标准按任务分档，不要一刀切：只写代码时，`arm-none-eabi-gcc --version` 加上 `cmake`/`ninja`（或 `make`）能执行即可；要烧录才需要 `STM32_Programmer_CLI --version` 或 OpenOCD；要单步调试才需要 OpenOCD 或 ST-LINK GDB server。VS Code 能跳转到 `stm32f1xx_hal.h` 属于工程索引正常，与工具链安装是两件事。缺的项按本次任务判定，不因为没装调试器就说环境不合格。
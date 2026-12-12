---
name: stm32f1-build
description: 构建 STM32F103 固件，处理 CMake/Ninja、Makefile 与手工 GCC 工程的编译链接问题，并识别 Keil/IAR 工程、给出对应排查线索。用于查找编译器、选择预设、检查 ELF/map 与 Flash/RAM 占用，以及 HAL1、启动文件、链接脚本相关错误。
license: MIT
---

# STM32F1 构建

1. 先识别构建体系：CubeMX CMake（`CMakeLists.txt` + `CMakePresets.json`）、CubeMX Makefile（`Makefile`）、Keil（`.uvprojx`）、IAR（`.ewp`）。沿用已有体系，不强行转换。本包对 Keil/IAR 只给体系识别与常见错误线索，完整的 IDE 构建流程以其自带工具链文档为准。
2. CMake/Ninja 按[构建步骤](references/build.md)：`cmake --preset Debug` → `cmake --build --preset Debug -j`。
3. Makefile：`make -j8`，产物在 `build/`。
4. 失败按[错误定位](references/errors.md)从第一条有效错误看起，不靠删代码或关告警掩盖根因。
5. 成功后给出实际 ELF/HEX/BIN 路径、构建配置（Debug/Release）、Flash/RAM 占用。
6. 编译器能跑不等于构建成功；ELF 存在不等于是本次生成的。检查时间戳和退出码。

## 关键约束

- C8T6 的 Flash 64 KiB、RAM 20 KiB，链接脚本 `STM32F103C8Tx_FLASH.ld` 要匹配；部分兼容片实际 128 KiB，改之前先确认。
- HAL 工程必须定义 `STM32F103xB` 和 `USE_HAL_DRIVER`；纯裸机寄存器工程不需要 HAL 宏，但必须配套正确的启动文件和链接脚本。简单闪灯可复用 project 技能中的裸机模板。
- 输出格式：烧录常用 `.elf`（带地址，可调试）或 `.hex`；`.bin` 需要手动指定 `0x08000000`。
- Release 用 `-Os`，Debug 用 `-Og -g3`；不要用 `-O3` 调外设时序。

完成标准：构建退出码为 0，ELF 时间戳是本次，`size` 结果在 Flash/RAM 容量内，错误日志为空。
---
name: stm32f1-project
description: 创建或接手 STM32F103C8T6 工程，识别完整型号、CubeMX 的 ioc、HAL1、启动文件、链接脚本、构建目标，并为 VS Code 补齐配置。用于新建、官方例程导入、旧工程整理和重新生成时保护应用代码。
license: MIT
---

# STM32F1 工程

按本次需求选择场景，不把整篇资料当执行清单。型号、引脚、频率、路径均须替换为真实值。

1. 从 `.ioc`、`startup_stm32f103xb.s`、`STM32F103C8Tx_FLASH.ld`、`STM32F103xB` 宏和构建脚本确认型号；不凭文件夹名判断。
2. 新建按[创建步骤](references/create.md)：CubeMX 选 `STM32F103C8Tx`，RCC 用 HSE 晶振，SYS 用 Serial Wire，时钟 72 MHz，Toolchain 选 CMake（6.11+）或 Makefile。
- CubeMX 不可用且需求只是简单 GPIO 闪灯时，按[无 CubeMX 快速起步](references/no-cubemx-blink.md)使用裸机模板；复杂外设仍优先按 CubeMX/HAL 流程。
3. 接手他人工程或例程，读[识别与示例](references/existing.md)，先构建原工程再改，不整体重写。
4. 补齐 VS Code 三份配置：从 `assets/` 复制 `tasks.json`、`launch.json`、`c_cpp_properties.json`，按实际工程名和路径修改。
5. 修改 `.ioc` 后重新生成前先读[重新生成](#重新生成)注意事项；应用代码只写在 `USER CODE BEGIN/END` 区或独立源文件。
6. 需要可构建交付时进入[构建技能](../stm32f1-build/SKILL.md)拿到 ELF，再说明是否具备烧录与板端测试条件。

## 重新生成

- CubeMX 只覆盖它管理的文件；`USER CODE` 区之外的手改内容会在重新生成时丢失。
- 新增源文件要手动加入 CMake/Makefile；CubeMX 不会自动收录 `Core/Src` 之外的文件。
- 先备份或提交 git，再生成；生成后 diff 检查 `main.c`、`stm32f1xx_it.c`、`.ioc`。
- 不要在生成目录里直接改 HAL 驱动；需要改就复制到应用层。

完成标准：型号、时钟、启动文件、链接脚本和构建体系一致，工程能编译，应用代码位置清晰。
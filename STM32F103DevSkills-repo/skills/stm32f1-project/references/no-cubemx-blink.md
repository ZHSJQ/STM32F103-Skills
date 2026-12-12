# CubeMX 不可用时的简单闪灯工程

仅用于“最小化 GPIO/LED 闪烁”一类需求，且用户接受裸机寄存器代码、不要求 `.ioc` 或 HAL。不要因 CubeMX 缺失就阻塞简单 bring-up，也不要把此模板扩展成完整 HAL 工程。

## 模板

从 `assets/minimal-blink-cmake/` 复制以下内容到工程根目录：

- `CMakeLists.txt`、`CMakePresets.json`、`cmake/arm-none-eabi.cmake`
- `STM32F103C8Tx_FLASH.ld`、`startup/startup_stm32f103xb.s`、`src/main.c`

模板使用 CMake + Ninja + `arm-none-eabi-gcc`，不依赖 CubeMX、HAL 或 CMSIS；链接脚本按 64 KiB Flash / 20 KiB SRAM 配置，启动文件负责复制 `.data`、清零 `.bss`。改工程名时同步改 `project()`/目标名和输出文件名。

## 板级参数

- 模板为常见 Blue Pill：外部晶振 8 MHz，尝试 HSE × 9 到 72 MHz，HSE/PLL 失败时回退 HSI 8 MHz。晶振频率不同的板子必须相应修改，不能照抄时钟参数。
- PC13 低电平点亮只适用于常见 Blue Pill 接法；其他板卡先核对板载 LED 原理图或实测引脚。
- 不要把 `STM32F1xx_MD` / Device ID `0x410` 当成完整料号证明；ST-Link 报告的系列和容量要与用户给出的料号、芯片标记互相核对。
- 模板只配了 CPU 与 APB 分频，**没有配 ADC 预分频**：复位默认 `PCLK2/2 = 36 MHz`，超过 F103 的 14 MHz 上限。要在这个模板上加 ADC，先把 `RCC_CFGR` 的 ADCPRE 设为 `/6`（12 MHz），并确认采样时间。

## 构建与烧录

```sh
cmake --preset Debug
cmake --build --preset Debug
st-flash --reset write build/Debug/<name>.bin 0x08000000
```

先检查链接脚本把镜像放在 Flash 起始地址，且板上没有需要保留的 bootloader；BIN 必须显式带地址。构建成功、Flash 写入并校验成功、复位后 LED 实际闪烁是三个不同状态，分别报告。

# STM32F103C8T6 Blink

裸机 C 工程，目标为常见 Blue Pill（STM32F103C8T6、8 MHz HSE、PC13 低电平点亮 LED）。启动时尝试将 HSE 8 MHz 配置为 72 MHz；若 HSE/PLL 未就绪则回退到 HSI 8 MHz。PC13 每 500 ms 翻转一次。

工程用寄存器直接控制，不依赖 CubeMX、HAL 或 CMSIS；启动文件和链接脚本按 C8T6 的 64 KiB Flash、20 KiB RAM 配置。

## 构建

要求 `arm-none-eabi-gcc`（含 `objcopy`/`size`）、CMake 3.22+、Ninja。

```sh
cmake --preset Debug
cmake --build --preset Debug
```

输出在 `build/Debug/`：`STM32F103C8T6_Blink.elf`、`.hex`、`.bin` 和 `.map`。

## 烧录

通过 ST-Link SWD 烧录 ELF 或 HEX 到 `0x08000000`，保持 BOOT0 为 0，然后复位。常见 Blue Pill 的板载 LED 接 PC13，低电平点亮。其他 F103C8T6 板卡请先核对 LED 引脚和有效电平。

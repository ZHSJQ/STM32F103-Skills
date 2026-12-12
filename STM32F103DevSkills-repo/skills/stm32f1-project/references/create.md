# 用 CubeMX 新建 F103C8T6 工程

以下为 CubeMX 6.11+ 界面（英文）。菜单名称随版本略有差异，以实际界面为准。

## 1. 选芯片

- `File → New Project` → Part Number 搜索 `STM32F103C8Tx` → 选中 LQFP48 的 C8T6 → `Start Project`。
- 确认右上角型号是 `STM32F103C8Tx`，不是 `C6`、`CBTx`。

## 2. 系统与调试

| 位置 | 设置 | 说明 |
| --- | --- | --- |
| System Core → SYS | Debug: `Serial Wire` | 保留 PA13/PA14 给 SWD，释放 PA15/PB3/PB4 |
| System Core → SYS | Timebase Source: `SysTick` | 用 FreeRTOS 时改成一个空闲的 `TIM2`/`TIM3`/`TIM4`（C8T6 无 TIM6/TIM7） |
| System Core → RCC | High Speed Clock (HSE): `Crystal/Ceramic Resonator` | 蓝板为 8 MHz 晶振 |
| System Core → RCC | Low Speed Clock (LSE): 按板卡 | 不用 RTC 可留 Disable |

## 3. 时钟树

目标：SYSCLK 72 MHz。

| 节点 | 值 |
| --- | --- |
| HSE | 8 MHz |
| PLL Source | HSE |
| PLLMul | ×9 |
| SYSCLK | 72 MHz |
| AHB Prescaler | /1 → HCLK 72 MHz |
| APB1 Prescaler | /2 → 36 MHz（上限 36） |
| APB2 Prescaler | /1 → 72 MHz |
| ADC Prescaler | /6 → 12 MHz（上限 14） |
| USB Prescaler | /1.5 → 48 MHz（用 USB 时） |
| Flash Latency | 2 WS（48 < HCLK ≤ 72） |

`HSE_VALUE` 在 `stm32f1xx_hal_conf.h` 中应为 `8000000`；板子换晶振时同步修改，否则串口波特率会偏。

## 4. 外设

按需求在 Pinout 视图启用：USART1（PA9/PA10）、I2C1（PB6/PB7）、SPI1（PA5/PA6/PA7）、TIM2 PWM（PA0）、ADC1 IN1（PA1）等。注意 PA0 同时是 TIM2_CH1 和 ADC1_IN0，不能既做 PWM 又做 ADC 采样；同一引脚被两个外设占用时 CubeMX 会标红，先解决冲突。

## 5. 工程设置

`Project Manager`：

| 项 | 建议 |
| --- | --- |
| Project Name | 英文、无空格 |
| Toolchain/IDE | `CMake`（6.11+）或 `Makefile` |
| Application Structure | Advanced（外设初始化拆成 `MX_xxx_Init`） |
| Copy only necessary library files | 勾选，减小体积 |
| Generate peripheral initialization as a pair of .c/.h files | 可选，外设多时更清晰 |
| Minimum Heap/Stack | 默认 0x200/0x400，使用 printf 或递归时加大 |

`Code Generator`：勾选 `Generate peripheral initialization as a pair of .c/.h files` 时，`main.c` 只保留调用。

## 6. 生成后目录

```text
Core/Inc/            main.h, stm32f1xx_hal_conf.h, stm32f1xx_it.h, mx_*.h
Core/Src/            main.c, stm32f1xx_it.c, stm32f1xx_hal_msp.c, system_stm32f1xx.c
Drivers/             CMSIS + STM32F1xx_HAL_Driver
Core/Startup/         startup_stm32f103xb.s（部分版本生成在工程根目录）
STM32F103C8Tx_FLASH.ld
CMakeLists.txt / Makefile, CMakePresets.json, cmake/gcc-arm-none-eabi.cmake
<name>.ioc
```

## 7. 首次构建校验

CMake：

```bash
cmake --preset Debug
cmake --build --preset Debug -j
```

Makefile：

```bash
make -j8
```

产物在 `build/Debug/`（CMake）或 `build/`（Makefile），应出现 `.elf`、`.hex`、`.bin`。构建通过后再进入外设配置，不要在模板未通过时叠加功能。

## 8. 常见生成问题

- 生成报 `Java` 相关错误：CubeMX 自带 JRE，检查安装完整性。
- CMake 找不到工具链：确认 `cmake/gcc-arm-none-eabi.cmake` 存在，或手动传 `-DCMAKE_TOOLCHAIN_FILE`。
- 生成后编译报 `arm-none-eabi-gcc not found`：把工具链加入 PATH，或在 CMake 工具链文件里写绝对路径。
- 蓝板 LED 不亮：PC13 是低电平点亮，且驱动能力有限，不要直接驱动大电流负载。

## 9. VS Code 模板替换清单

`assets/` 里的三份配置是模板，套用前逐项核对：

- `${workspaceFolderBasename}` 假定「工程目录名 = CubeMX 工程名」（CMake 的 `project()` 名 / Makefile 的 `TARGET`）。不一致时改成实际名字，否则调试会报找不到 ELF。
- CMake 工程产物：`build/Debug/<name>.elf`；Makefile 工程产物：`build/<name>.elf`，同时把 `launch.json` 的 `preLaunchTask` 和 `tasks.json` 烧录任务的 `dependsOn` 改成 `build (make)`。
- `STM32_Programmer_CLI` 不在 PATH 时，在 `tasks.json` 里写绝对路径。
- `svdFile` 是可选字段，路径按实际下载的 SVD 文件改；不填不影响调试，只是没有外设寄存器视图。
- 调试前确认 `.elf` 是本次构建产物，路径与时间戳都要对。
# 接手已有工程与官方例程

## 先识别工程类型

| 特征文件 | 类型 | 处理 |
| --- | --- | --- |
| `.ioc` | CubeMX 工程 | 可直接用 CubeMX 打开；确认生成时的 Toolchain |
| `.uvprojx` | Keil MDK | 保留 Keil 构建，或另建 CubeMX 工程移植应用代码 |
| `.cproject` / `.project` | STM32CubeIDE | 保留 CubeIDE，或提取 `Core/`、`Drivers/` 到 CMake 工程 |
| `Makefile` | CubeMX Makefile | `make -j` 构建 |
| `CMakeLists.txt` + `CMakePresets.json` | CubeMX CMake | `cmake --preset Debug` |
| `stm32f10x.h` + `stm32f10x_xxx.c` | 标准库（SPL）工程 | 不强行改 HAL；按现有库维护 |

## 识别关键参数

```bash
grep -R "STM32F103" --include=*.ioc --include=*.ld --include=*.h -n .
grep -n "HSE_VALUE\|HSI_VALUE" Core/Inc/stm32f1xx_hal_conf.h
head -30 STM32F103C8Tx_FLASH.ld
```

确认：Flash/RAM 大小、`STM32F103xB` 宏、HSE 频率、启动文件型号（`startup_stm32f103xb.s` 对应 64/128 KiB 中容量）。

## 官方例程

STM32CubeF1 固件包路径：

```text
STM32Cube_FW_F1_V1.8.x/Projects/STM32F103RB-Nucleo/Examples/...
STM32Cube_FW_F1_V1.8.x/Projects/STM32F103RB-Nucleo/Applications/FreeRTOS/...
```

C8T6 与 RB 的差异主要是 Flash/RAM 与部分引脚，例程的时钟与外设代码可参考，但**必须按 C8T6 的链接脚本、启动文件和引脚重新配置**，不能直接烧 RB 的工程。

## 从 C5 / HAL2 工程迁回 F1

| HAL2（C5） | HAL1（F1） |
| --- | --- |
| `hal_uart_handle_t` | `UART_HandleTypeDef` |
| `hal_uart_init(&h, ...)` | `HAL_UART_Init(&huart1)` |
| `mx_system_init()` | `HAL_Init()` + `SystemClock_Config()` + `MX_GPIO_Init()` |
| `hal_i2c_master_transmit()` | `HAL_I2C_Master_Transmit()` |
| 时钟树 PSI 等 | HSE + PLL9，APB1 分频 |

只迁移业务逻辑与外设语义，不要逐行改名。

## 从标准库（SPL）迁到 HAL1

- 寄存器直接操作可保留在应用层，但不要与 HAL 同时初始化同一外设。
- `RCC_APB2PeriphClockCmd` → `__HAL_RCC_GPIOA_CLK_ENABLE()`。
- `GPIO_Init` → `HAL_GPIO_Init`，结构体字段不同。
- 中断服务函数名保持 `USART1_IRQHandler`，内部改调 `HAL_UART_IRQHandler(&huart1)`。

## 重新生成前的检查

1. `git status` 干净或已备份。
2. 记录自己改过的文件与 `USER CODE` 区内容。
3. 生成后 diff：`main.c`、`stm32f1xx_it.c`、`stm32f1xx_hal_msp.c`、`.ioc`。
4. 新外设初始化函数是否被 `main.c` 调用。
5. 新增源文件是否进入构建脚本。
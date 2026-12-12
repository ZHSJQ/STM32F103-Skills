# 移植到 F1 / HAL1

## 从 HAL2（C5）迁回

| HAL2 | HAL1（F1） |
| --- | --- |
| `hal_uart_handle_t h; hal_uart_init(&h, ...)` | `UART_HandleTypeDef huart1; HAL_UART_Init(&huart1);` |
| `hal_uart_transmit(&h, buf, len)` | `HAL_UART_Transmit(&huart1, buf, len, timeout)` |
| `hal_gpio_set(...)` | `HAL_GPIO_WritePin(...)` |
| `hal_i2c_master_transmit(...)` | `HAL_I2C_Master_Transmit(...)` |
| `mx_system_init()` | `HAL_Init(); SystemClock_Config(); MX_GPIO_Init();` |
| 返回 `hal_status_t` | 返回 `HAL_StatusTypeDef` |

只迁业务逻辑和外设语义；不要逐行改名，也不要把 HAL2 的头文件带进来。

## 从标准库（SPL）迁到 HAL1

| SPL | HAL1 |
| --- | --- |
| `RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE)` | `__HAL_RCC_GPIOA_CLK_ENABLE()` |
| `GPIO_Init(GPIOA, &GPIO_InitStructure)` | `HAL_GPIO_Init(GPIOA, &g)` |
| `USART_SendData(USART1, ch)` | `HAL_UART_Transmit(&huart1, &ch, 1, 10)` |
| `TIM_SetCompare1(TIM2, v)` | `__HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_1, v)` |
| `ADC_SoftwareStartConvCmd` | `HAL_ADC_Start(&hadc1)` |
| `NVIC_Init(&nvic)` | `HAL_NVIC_SetPriority` + `HAL_NVIC_EnableIRQ` |

注意：SPL 与 HAL 不要同时初始化同一个外设，否则中断向量和寄存器状态会互相打架。

## 从 Arduino / 其他 MCU 迁

- `pinMode/digitalWrite` → `HAL_GPIO_Init` + `HAL_GPIO_WritePin`，先开 GPIO 时钟。
- `delay(ms)` → `HAL_Delay(ms)`，但调度器启动前或中断里不可用。
- `Serial` → UART 句柄 + 中断/DMA 环形缓冲。
- `analogRead` → ADC 单次转换；多通道要扫描 + DMA。
- `attachInterrupt` → EXTI + `HAL_GPIO_EXTI_Callback`，消抖放应用层。
- 第三方传感器库如果直接操作寄存器，先确认它面向的是 F1 还是别的系列。

## 外设驱动分层

```text
app/        业务逻辑，不直接碰寄存器
bsp/        板级：LED、按键、电源、接口定义
drivers/    传感器/屏幕协议，只依赖 bsp 提供的读 written/read/delay
Core/       CubeMX 生成的初始化，尽量不改
```

驱动里用函数指针或弱符号对接 `i2c_write/read`、`spi_transfer`、`delay_ms`，换板子时只改 bsp。

## 常见移植坑

- 时钟不同：F1 是 72 MHz，代码里写死的延时/波特率要按 `HAL_RCC_GetHCLKFreq()` 重算。
- 中断优先级：F1 只有 4 位，其他系列可能是 3–4 位；`configPRIO_BITS` 要匹配。
- Flash 页大小 1 KiB，写 Flash 的驱动不能照搬大页系列。
- 没有 FPU：浮点运算靠软件库，控制环里少用 `double`。
- RAM 只有 20 KiB：大数组、printf 缓冲、RTOS 堆都要算总量。
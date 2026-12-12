---
name: stm32f1-configure
description: 用 STM32CubeMX 配置 STM32F103C8T6 的引脚、72 MHz 时钟、GPIO/EXTI、USART、I2C/SPI、TIM/PWM/编码器、ADC、DMA/中断和 FreeRTOS。用于修改 ioc、查询实际参数、解决引脚冲突和配置不生效。
license: MIT
---

# STM32F1 配置

命令与参数中的型号、引脚、频率只作示例，必须换成实际板卡与工程值。只读取当前任务对应的章节。

1. 确认完整型号、封装、HSE 频率、现有 `.ioc` 与应用代码范围；已有工程先只读检查。
2. 按顺序配置：RCC/SYS → 时钟树 → 引脚 → 外设 → DMA/NVIC → FreeRTOS → 生成代码。
3. 每改一项回读引脚视图，确认没有被其他外设占用；复用功能要查「Alternate Function」而不是硬接。
4. 引脚、时钟、外设分别读对应参考：

| 任务 | 参考 |
| --- | --- |
| 72 MHz 时钟树、HSE、Flash 等待周期、ADC/USB 时钟 | [时钟](references/clocks.md) |
| GPIO 输入输出、上下拉、EXTI、AFIO 重映射、JTAG 引脚 | [GPIO/EXTI](references/gpio-exti.md) |
| USART1/2/3 引脚、波特率、中断/DMA、printf | [UART](references/uart.md) |
| I2C1/2、SPI1/2、上拉、时序、F1 I2C 已知问题 | [I2C/SPI](references/i2c-spi.md) |
| TIM PWM、输入捕获、编码器、ADC 校准与多通道 | [TIM/ADC](references/tim-adc.md) |
| DMA1 通道映射、NVIC 优先级、冲突检查 | [DMA/中断](references/dma-irq.md) |
| FreeRTOS 配置、CMSIS-RTOS 版本、时间基准、堆栈 | [RTOS](references/freertos.md) |

5. 修改后重新生成，先 diff 再编译；只把应用代码放在 `USER CODE` 区或独立文件。
6. 完成时分别说明：配置回读结果、生成代码、构建结果、板端实测结果（没有硬件就说没测）。

## 常见错配

- 串口乱码：`HSE_VALUE` 与实际晶振不符，或时钟树没到 72 MHz。
- PA15/PB3/PB4 不受控：JTAG 未关闭，SYS Debug 要选 `Serial Wire`。
- PWM 频率不对：忘记 APB1 定时器时钟是 72 MHz（×2），不是 36 MHz。
- ADC 值漂移：ADC 时钟超过 14 MHz，或采样时间过短。
- 进不了中断：NVIC 未使能，或优先级分组与 FreeRTOS 冲突。
- I2C 卡死：缺上拉电阻，或触发 F1 的 BUSY 标志问题。
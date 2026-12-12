# DMA 与中断

## DMA1 通道映射（F103）

通道是固定绑定的，选错不会报错，只会没数据。

| 通道 | 外设请求 |
| --- | --- |
| Ch1 | ADC1、TIM2_CH3、TIM4_CH1 |
| Ch2 | SPI1_RX、USART3_TX、TIM1_CH1、TIM2_UP、TIM3_CH3 |
| Ch3 | SPI1_TX、USART3_RX、TIM1_CH2、TIM3_CH4、TIM3_UP |
| Ch4 | SPI2_RX、USART1_TX、I2C2_TX、TIM1_CH4、TIM1_TRIG/COM、TIM4_CH2 |
| Ch5 | SPI2_TX、USART1_RX、I2C2_RX、TIM1_UP、TIM2_CH1、TIM4_CH3 |
| Ch6 | USART2_RX、I2C1_TX、TIM1_CH3、TIM3_CH1、TIM3_TRIG |
| Ch7 | USART2_TX、I2C1_RX、TIM2_CH2、TIM2_CH4、TIM4_UP |

CubeMX 会自动分配，但手工改外设时要重新核对；同一通道不能被两个外设同时占用。

## 中断优先级

- F103 的 NVIC 有 4 位优先级，共 16 级（0 最高）。
- `HAL_NVIC_SetPriority(IRQn, preempt, sub)`；`HAL_NVIC_EnableIRQ(IRQn)`。
- 建议：通信/控制环 5–7，按键/串口 8–10，SysTick 最低（15）。

FreeRTOS 下：

- 调用 `xxxFromISR` 的中断，抢占优先级数值必须 **≥ 5**（即 0–4 的中断里绝对不能调用 FreeRTOS API）。`configMAX_SYSCALL_INTERRUPT_PRIORITY` 写成寄存器原始值是 `5 << 4 = 80`，两种表示别混。
- `configPRIO_BITS` 必须是 4。
- 优先级分组用 `NVIC_PRIORITYGROUP_4`（4 位抢占，0 位子优先级），此时 `HAL_NVIC_SetPriority` 的第三个参数必须为 0。

## 中断服务函数

HAL 生成的中断入口在 `Core/Src/stm32f1xx_it.c`，例如：

```c
void DMA1_Channel4_IRQHandler(void) { HAL_DMA_IRQHandler(&hdma_usart1_tx); }
void USART1_IRQHandler(void)        { HAL_UART_IRQHandler(&huart1); }
void TIM2_IRQHandler(void)          { HAL_TIM_IRQHandler(&htim2); }
```

- 不要删掉 HAL 的调用，否则回调不会触发。
- 自定义代码写在 `USER CODE` 区。
- 共享变量加 `volatile`，多字节数据在中断与主循环之间传递要考虑原子性。

## DMA 使用要点

```c
HAL_UART_Transmit_DMA(&huart1, buf, len);   // buf 在传输完成前不能释放或改写
HAL_ADC_Start_DMA(&hadc1, (uint32_t*)adc_buf, N);
```

- DMA 缓冲区用全局或静态数组，不要用函数栈上的局部数组。
- 循环模式适合 ADC 连续采样；普通模式适合一次性收发。
- 传输完成回调：`HAL_UART_TxCpltCallback`、`HAL_ADC_ConvCpltCallback`；错误回调里检查 `hdma->ErrorCode`。

## 常见冲突

| 现象 | 原因 |
| --- | --- |
| 串口 DMA 只发一次 | 缓冲区被复用，或没重新启动传输 |
| ADC 多通道数据错位 | 没开扫描 + DMA，或缓冲区类型写成 `uint16_t` |
| 程序卡在 `HAL_DMA_Start` | 通道被占用，`hdma->State` 不是 READY |
| 中断进不去 | `HAL_NVIC_EnableIRQ` 未调用，或优先级被 FreeRTOS 屏蔽 |
| 偶发 HardFault | DMA 写越界，或缓冲区在栈上已失效 |
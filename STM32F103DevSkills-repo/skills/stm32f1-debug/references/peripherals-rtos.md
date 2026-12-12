# 外设与 RTOS 诊断

## 串口没数据/乱码

1. 时钟：`HAL_RCC_GetPCLK2Freq()` 是否 72 MHz，`HSE_VALUE` 是否 8 MHz。
2. 引脚：TX/RX 是否接反，USART1 是否 PA9/PA10。
3. 配置：波特率、8N1、是否开了 `HAL_UART_Receive_IT`。
4. 中断：`USART1_IRQHandler` 是否调用 `HAL_UART_IRQHandler`，NVIC 是否使能。
5. 硬件：USB-TTL 电平 3.3 V，共地。

## DMA 收不到/只收一次

- `hdma->State` 是否为 READY；上次传输未完成时新请求返回 BUSY。
- 通道映射是否正确（USART1_RX=Ch5，USART1_TX=Ch4）。
- 回调里是否重新启动接收。
- 缓冲区是否被释放或复用。
- 循环模式 vs 普通模式是否搞反。

## I2C 卡 BUSY

- 先查上拉与供电；SDA/SCL 是否被从机拉死。
- 软件复位 I2C 外设，重新 `HAL_I2C_Init`。
- 必要时 GPIO 模拟 9 个时钟解锁。
- 确认地址是 8 位写地址（7 位左移）。

## SPI 无数据

- NSS 是否被正确拉低（软件 NSS 时用 GPIO 控制）。
- CPOL/CPHA 与从机手册是否一致。
- 时钟是否超过从机上限。
- 只发不收时也要给接收缓冲，或用 `HAL_SPI_Transmit`。

## ADC 值异常

- ADC 时钟 ≤14 MHz。
- 采样时间是否足够（高阻信号加长）。
- 多通道是否用扫描 + DMA，缓冲区是否 `uint32_t`。
- 参考电压是否稳定；Vrefint 可用来反推实际 VDD。
- 上电是否执行了校准。

## FreeRTOS 卡死

| 现象 | 检查 |
| --- | --- |
| 不进入调度 | `osKernelStart()`/`vTaskStartScheduler()` 是否调用，堆是否够 |
| 某任务不跑 | 优先级被更高任务饿死，或阻塞在永远不来的队列 |
| 随机 HardFault | 栈溢出、ISR 里调用了非 FromISR API |
| 中断不响应 | 优先级数值低于 `configMAX_SYSCALL_INTERRUPT_PRIORITY` 却被 FreeRTOS 屏蔽 |
| `HAL_Delay` 卡死 | 时基定时器优先级设置错误，或调度器未启动 |
| 堆耗尽 | `xPortGetFreeHeapSize()`、加大 `configTOTAL_HEAP_SIZE` |

## 常用观测

```c
uxTaskGetStackHighWaterMark(NULL);   // 当前任务剩余栈（字）
xPortGetFreeHeapSize();
HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13); // 用 LED/逻辑分析仪看执行节奏
```

## 定位顺序

1. 复现条件固定。
2. 用 LED/GPIO 或串口打点，确认卡在哪一步。
3. 看外设寄存器（SVD 视图）判断是配置没生效还是数据没来。
4. 再改代码；每次只改一个因素。
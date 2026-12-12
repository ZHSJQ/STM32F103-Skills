# FreeRTOS 配置（CubeMX）

## 启用

`Middleware → FREERTOS → Interface: CMSIS_V1`（或 CMSIS_V2）。C8T6 只有 20 KiB SRAM，任务数量按实际栈、堆与缓冲区预算决定，不要照抄别人的任务数。

| 参数 | 建议 | 说明 |
| --- | --- | --- |
| `configTOTAL_HEAP_SIZE` | 6–10 KiB 起 | 默认 3072 常不够，创建失败先加大 |
| `configMAX_PRIORITIES` | 7 | 数值越大优先级越高 |
| `configUSE_PREEMPTION` | 1 | 抢占式 |
| `configUSE_TIME_SLICING` | 1 | 同优先级轮转 |
| `configCHECK_FOR_STACK_OVERFLOW` | 2 | 调试期必开 |
| `configUSE_IDLE_HOOK` | 0/1 | 需要低功耗时开 |
| `configUSE_TICK_HOOK` | 0 | 一般不用 |
| Timebase Source | TIM2 / TIM3 / TIM4 里挑一个没被占用的 | 不要和 SysTick 抢；C8T6 只有 TIM1–TIM4，**没有 TIM6/TIM7** |

CubeMX 启用 FreeRTOS 时通常会把 HAL 时基从 SysTick 换到一个定时器，但**不要假定它一定换对**：核对生成的 `SysTick_Handler`、HAL timebase 源文件和 FreeRTOS tick 配置，避免重复或漏 tick，也确认 `HAL_Delay` 实际依赖哪个时基。

## 任务

CMSIS-RTOS v1：

```c
void LedTask(void const *arg)
{
  for (;;) {
    HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);
    osDelay(500);
  }
}

osThreadDef(led, LedTask, osPriorityNormal, 0, 256); // 栈单位：字节
osThreadId ledId = osThreadCreate(osThread(led), NULL);
```

原生 API：

```c
xTaskCreate(LedTask, "led", 256, NULL, 3, NULL);      // 栈单位：字（4 字节）
```

同一个工程不要混用两套 API 的栈单位概念。

## 队列与信号量

```c
osMessageQDef(q, 8, uint32_t);
osMessageQId q = osMessageCreate(osMessageQ(q), NULL);
osMessagePut(q, value, osWaitForever);
osMessageGet(q, osWaitForever);

osSemaphoreDef(s);
osSemaphoreId s = osSemaphoreCreate(osSemaphore(s), 1);
osSemaphoreWait(s, osWaitForever);
osSemaphoreRelease(s);
```

ISR 中必须用 `FromISR` 版本（原生 API）或 CMSIS 的 `osMessagePut` 在中断中的受限用法；不要在中断里调用会阻塞的 `osDelay`、`osMutexWait`。

## 优先级设计

- 控制环/通信收包 > 业务处理 > LED/日志 > 空闲。
- 高优先级任务不能死循环不让出 CPU，否则低优先级饿死。
- 使用 `osPriorityIdle+1` 起步，逐级加，不要全设成 `osPriorityRealtime`。

## 栈与堆

- 栈溢出症状：随机 HardFault、变量被改写、任务不调度。
- 调试期把每个任务栈先给足（512–1024 字节），稳定后再压。
- 堆不够时 `xTaskCreate`/`osThreadCreate` 返回 NULL，先加 `configTOTAL_HEAP_SIZE`。
- `vApplicationStackOverflowHook` 里点亮 LED 或打印任务名，便于定位。

## 常见问题

| 现象 | 原因 |
| --- | --- |
| 一启动就 HardFault | 中断优先级低于 `configMAX_SYSCALL_INTERRUPT_PRIORITY` 却调用了 FreeRTOS API |
| 任务不切换 | 忘记 `osKernelStart()`，或中断里关了中断没开 |
| `HAL_Delay` 卡死 | 时基定时器中断优先级被设得比 `configMAX_SYSCALL_INTERRUPT_PRIORITY` 低 |
| 内存耗尽 | 堆太小或任务创建后没删除 |
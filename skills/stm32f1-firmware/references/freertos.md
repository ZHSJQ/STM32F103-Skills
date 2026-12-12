# FreeRTOS 任务与同步（代码层）

## 原生 API

```c
static QueueHandle_t q;

static void Producer(void *arg)
{
  uint32_t v = 0;
  for (;;) {
    xQueueSend(q, &v, portMAX_DELAY);
    v++;
    vTaskDelay(pdMS_TO_TICKS(100));
  }
}

static void Consumer(void *arg)
{
  uint32_t v;
  for (;;) {
    if (xQueueReceive(q, &v, portMAX_DELAY) == pdTRUE) {
      // 处理
    }
  }
}

void app_start(void)
{
  q = xQueueCreate(8, sizeof(uint32_t));
  xTaskCreate(Producer, "pro", 128, NULL, 3, NULL); // 栈：字
  xTaskCreate(Consumer, "con", 128, NULL, 2, NULL); // 栈：字
  vTaskStartScheduler();
}
```

## CMSIS-RTOS v1

```c
osMessageQDef(q, 8, uint32_t);
osMessageQId q;

osThreadDef(consumer, Consumer, osPriorityNormal, 0, 256); // 栈：字节

void app_start(void)
{
  q = osMessageCreate(osMessageQ(q), NULL);
  osThreadCreate(osThread(consumer), NULL);
  osKernelStart();
}
```

`osThreadDef` 的栈单位是字节，`xTaskCreate` 是字；两者不要混。

## 中断中使用

```c
void HAL_GPIO_EXTI_Callback(uint16_t pin)
{
  BaseType_t woken = pdFALSE;
  uint32_t ev = pin;
  xQueueSendFromISR(q, &ev, &woken);
  portYIELD_FROM_ISR(woken);
}
```

- 只用 `FromISR` 系列；`xQueueSend`、`vTaskDelay` 在中断里会崩。
- 中断优先级必须不高于 `configMAX_SYSCALL_INTERRUPT_PRIORITY` 允许的范围（数值 ≥ 阈值）。
- 回调里不做长耗时处理，只入队/置标志。

## 信号量与互斥

```c
SemaphoreHandle_t bin = xSemaphoreCreateBinary();
xSemaphoreGiveFromISR(bin, &woken);

SemaphoreHandle_t mtx = xSemaphoreCreateMutex();
xSemaphoreTake(mtx, portMAX_DELAY);
// 临界区
xSemaphoreGive(mtx);
```

- 二值信号量用于事件通知，互斥量用于共享资源（I2C 总线、屏幕）。
- 不要在中断里拿互斥量。
- 优先级反转严重时启用 `configUSE_MUTEXES` 并考虑优先级继承（默认已开）。

## 任务设计

- 每个任务一个明确职责：采集、处理、通信、显示。
- 周期任务用 `vTaskDelayUntil` 保持节拍，避免累计漂移。
- 栈先给足再压：128 字（512 B）起步，含 printf 的任务给 256 字以上。
- 共享全局变量加锁或只用队列传递，别用裸全局变量跨任务读写。

## 调试钩子

```c
void vApplicationStackOverflowHook(TaskHandle_t xTask, char *pcTaskName)
{
  taskDISABLE_INTERRUPTS();
  for (;;) { /* 点灯或记录任务名 */ }
}

void vApplicationMallocFailedHook(void)
{
  for (;;) { }
}
```

配合 `uxTaskGetStackHighWaterMark()` 看剩余栈，`xPortGetFreeHeapSize()` 看剩余堆。
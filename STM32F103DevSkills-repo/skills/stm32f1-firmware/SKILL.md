---
name: stm32f1-firmware
description: 编写 STM32F103C8T6 的裸机或 FreeRTOS 应用，使用 HAL1 外设接口、回调、中断与 DMA，并把标准库或其他系列的驱动移植到 F1。用于功能开发、驱动集成、任务队列同步和现有工程维护。
license: MIT
---

# STM32F1 固件

1. 先确认型号、HAL 版本、生成文件与应用文件的边界、是否使用 FreeRTOS。
2. 从工程实际头文件（`stm32f1xx_hal_uart.h` 等）确认函数签名、参数单位和返回值，不要凭记忆构造 API。F1 的句柄类型是 `UART_HandleTypeDef`、`I2C_HandleTypeDef`，不是 HAL2 的 `hal_xxx_handle_t`。
3. 初始化顺序固定：`HAL_Init()` → `SystemClock_Config()` → `MX_GPIO_Init()` → 各 `MX_xxx_Init()`。顺序颠倒会出现外设时钟没开就配置的情况。
4. 按外设查[HAL1 API 速查](references/hal-api.md)，按来源查[移植](references/porting.md)，按 RTOS 查[任务与同步](references/freertos.md)。
5. 中断与 DMA 同时检查：回调是否重写、缓冲区生命周期、重入、错误分支、`volatile`。
6. 应用代码放在 `USER CODE` 区或 `Core/Src` 下自建文件，并加入构建脚本；不要修改 `Drivers/` 里的 HAL 源码。
7. 修改外设配置必须同步 `.ioc`，否则下次生成会被覆盖。

## 硬性约束

- 中断里不做阻塞调用：`HAL_Delay`、阻塞版 `HAL_UART_Transmit`、`printf` 都会拖垮实时性。
- `HAL_Delay` 依赖 SysTick；FreeRTOS 下时基通常换到空闲的 TIM2/TIM3/TIM4（C8T6 没有 TIM6/TIM7），不要在调度器启动前长时间延时。
- DMA 缓冲区必须是全局或静态存储，不能用栈上局部数组。
- 回调函数名固定（`HAL_UART_RxCpltCallback` 等），写在应用文件里，不要改 HAL 的弱定义。

完成标准：代码可编译、错误分支明确、说明哪些行为已在板上验证、哪些还需要硬件确认。
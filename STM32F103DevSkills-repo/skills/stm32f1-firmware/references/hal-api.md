# HAL1 API 速查（F1）

签名以 `STM32F1xx_HAL_Driver` 实际头文件为准；下面是高频用法与单位。

## 系统

```c
HAL_Init();                       // 复位外设、初始化 Flash 预取、SysTick 1 ms
HAL_RCC_ClockConfig(...);
HAL_Delay(100);                   // 单位 ms，依赖 SysTick
uint32_t f = HAL_RCC_GetHCLKFreq();
HAL_NVIC_SetPriority(USART1_IRQn, 5, 0);
HAL_NVIC_EnableIRQ(USART1_IRQn);
```

## GPIO

```c
HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_SET);
GPIO_PinState s = HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0);
HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);
```

## UART

```c
HAL_UART_Transmit(&huart1, (uint8_t*)buf, len, 100);   // 超时 ms，阻塞
HAL_UART_Receive_IT(&huart1, &byte, 1);
HAL_UART_Transmit_DMA(&huart1, buf, len);
HAL_UARTEx_ReceiveToIdle_DMA(&huart1, buf, sizeof(buf));
// 回调：HAL_UART_TxCpltCallback / RxCpltCallback / ErrorCallback / RxEventCallback
```

## I2C

```c
HAL_I2C_Master_Transmit(&hi2c1, dev8, buf, len, 100);
HAL_I2C_Master_Receive (&hi2c1, dev8, buf, len, 100);
HAL_I2C_Mem_Read (&hi2c1, dev8, reg, I2C_MEMADD_SIZE_8BIT, buf, len, 100);
HAL_I2C_IsDeviceReady(&hi2c1, dev8, trials, 100);
```

## SPI

```c
HAL_SPI_Transmit(&hspi1, buf, len, 100);
HAL_SPI_Receive(&hspi1, buf, len, 100);
HAL_SPI_TransmitReceive(&hspi1, tx, rx, len, 100);
```

## TIM

```c
HAL_TIM_Base_Start_IT(&htim2);
HAL_TIM_PWM_Start(&htim2, TIM_CHANNEL_1);
__HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_1, ccr);
__HAL_TIM_SET_AUTORELOAD(&htim2, arr);
HAL_TIM_IC_Start_IT(&htim3, TIM_CHANNEL_1);
uint32_t v = HAL_TIM_ReadCapturedValue(&htim3, TIM_CHANNEL_1);
HAL_TIM_Encoder_Start(&htim3, TIM_CHANNEL_ALL);
```

## ADC

```c
HAL_ADCEx_Calibration_Start(&hadc1);
HAL_ADC_Start(&hadc1);
HAL_ADC_PollForConversion(&hadc1, 10);
uint16_t raw = HAL_ADC_GetValue(&hadc1);
HAL_ADC_Start_DMA(&hadc1, (uint32_t*)buf, n);
```

## DMA

```c
HAL_DMA_Start(&hdma_usart1_tx, (uint32_t)src, (uint32_t)dst, len);
__HAL_DMA_GET_FLAG(&hdma, DMA_FLAG_TC4);
__HAL_DMA_CLEAR_FLAG(&hdma, DMA_FLAG_TC4);
```

## 返回码

`HAL_OK`、`HAL_ERROR`、`HAL_BUSY`、`HAL_TIMEOUT`。每个阻塞调用都要判返回值，不要默认成功。

## 弱回调清单（按需重写）

`HAL_GPIO_EXTI_Callback`、`HAL_UART_TxCpltCallback`、`HAL_UART_RxCpltCallback`、`HAL_UART_ErrorCallback`、`HAL_I2C_MemTxCpltCallback`、`HAL_SPI_TxRxCpltCallback`、`HAL_TIM_PeriodElapsedCallback`、`HAL_TIM_PWM_PulseFinishedCallback`、`HAL_ADC_ConvCpltCallback`。
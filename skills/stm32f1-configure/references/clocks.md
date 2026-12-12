# 时钟配置

## 目标时钟表（C8T6 + 8 MHz 晶振）

| 节点 | 设置 | 结果 |
| --- | --- | --- |
| HSE | Crystal/Ceramic Resonator | 8 MHz |
| PLL Source | HSE | 8 MHz |
| PLLMul | ×9 | 72 MHz |
| SYSCLK | PLLCLK | 72 MHz |
| AHB Prescaler | /1 | HCLK 72 MHz |
| APB1 Prescaler | /2 | PCLK1 36 MHz |
| APB2 Prescaler | /1 | PCLK2 72 MHz |
| ADC Prescaler | /6 | 12 MHz |
| USB Prescaler | /1.5 | 48 MHz |
| Flash Latency | 2 WS | 48–72 MHz 区间 |

约束：APB1 最高 36 MHz，APB2 最高 72 MHz，ADC 最高 14 MHz，USB 必须 48 MHz。

## 生成代码检查

```c
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef osc = {0};
  osc.OscillatorType = RCC_OSCILLATORTYPE_HSE;
  osc.HSEState = RCC_HSE_ON;
  osc.HSEPredivValue = RCC_HSE_PREDIV_DIV1;
  osc.PLL.PLLState = RCC_PLL_ON;
  osc.PLL.PLLSource = RCC_PLLSOURCE_HSE;
  osc.PLL.PLLMUL = RCC_PLL_MUL9;
  if (HAL_RCC_OscConfig(&osc) != HAL_OK) { Error_Handler(); }
  ...
  HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_2);
}
```

- `HSE_VALUE` 在 `Core/Inc/stm32f1xx_hal_conf.h`，默认 `8000000`。板子若是 12 MHz 晶振，必须改，否则 `HAL_RCC_GetHCLKFreq()` 与实际不符，串口、延时全偏。
- `SystemCoreClock` 由 `SystemCoreClockUpdate()` 或 `HAL_RCC_ClockConfig` 更新；自己改时钟后要重新调用。

## 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 程序停在 `Error_Handler` | HSE 未起振、晶振/负载电容不对 | 查焊接与晶振参数；临时改 HSI 验证 |
| 串口乱码 | 实际时钟与 `HSE_VALUE` 不一致 | 校正 `HSE_VALUE` 与时钟树 |
| 延时慢 9 倍 | 仍跑 HSI 8 MHz | 查 PLL 是否使能、`SystemClock_Config` 是否被调用 |
| USB 不识别 | 未配置 48 MHz 或 PA12 上拉 | USB 时钟 /1.5，DP 需 1.5 kΩ 上拉 |
| ADC 值跳动大 | ADC 时钟 >14 MHz | 分频到 12 MHz，加长采样时间 |

## RTC / LSE

- 需要 RTC 时启用 LSE 32.768 kHz；无晶振可用 LSI，但精度差。
- 改 RTC 时钟源后要重新生成 `MX_RTC_Init`，并注意备份域复位。

## 低功耗

- Sleep/Stop 前确认外设时钟与中断唤醒源；F1 的 Stop 模式会关掉大部分时钟。
- 唤醒后 `SystemClock_Config` 不会自动重跑，需要按参考手册恢复时钟。
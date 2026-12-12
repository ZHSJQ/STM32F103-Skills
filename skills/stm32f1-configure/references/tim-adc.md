# 定时器、PWM、编码器与 ADC

## 定时器时钟

- TIM2/3/4 挂在 APB1（36 MHz），但定时器时钟是 **72 MHz**（APB1 分频不为 1 时 ×2）。
- TIM1 挂在 APB2，72 MHz。
- 计算一律按 72 MHz，除非你把 APB1 设成 /1。
- **F103 的 TIM1/2/3/4 全部是 16 位计数器**，ARR/CCR 最大 65535。32 位的 TIM2 是 F4/F7 的特性，F1 上没有，不要照搬。

## PWM

公式：

\[
f_{PWM}=\frac{72\,000\,000}{(PSC+1)\times(ARR+1)}
\]

例：1 kHz、72 MHz → `(PSC+1)(ARR+1)=72000`，取 `PSC=71`、`ARR=999`。

```c
HAL_TIM_PWM_Start(&htim2, TIM_CHANNEL_1);
__HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_1, 500); // 占空比 50%（ARR=999）
```

- 改频率用 `__HAL_TIM_SET_AUTORELOAD`，改占空比用 `__HAL_TIM_SET_COMPARE`；运行中修改在更新事件后生效。
- 引脚（均为 LQFP48 可用）：TIM2 CH1–4 = PA0–PA3；TIM3 CH1–4 = PA6/PA7/PB0/PB1；TIM4 CH1–4 = PB6–PB9；TIM1 CH1–4 = PA8–PA11。
- 不可用：TIM3 的 PC6–PC9 全重映射、TIM4 的 PD12–PD15 重映射在 48 脚封装上没有这些引脚。

## 输入捕获

```c
HAL_TIM_IC_Start_IT(&htim3, TIM_CHANNEL_1);

void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim)
{
  uint32_t v = HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
  // 两次捕获差值 × 计数周期 = 脉宽/周期
}
```

F103 的定时器只有 16 位，测低频或大周期信号一定会溢出（65535 计满回绕）。处理方式：加大捕获预分频、降低计数频率，或在更新中断里累加溢出次数，再把「溢出次数 × 65536 + 捕获值」拼成完整时间。不要写「用 32 位 TIM2」这种移植自 F4/F7 的方案。

## 编码器

只有 TIM2/TIM3/TIM4 支持编码器模式，CH1/CH2 接 A/B 相。

```c
HAL_TIM_Encoder_Start(&htim3, TIM_CHANNEL_ALL);
int16_t cnt = (int16_t)__HAL_TIM_GET_COUNTER(&htim3);
// 方向：__HAL_TIM_IS_TIM_COUNTING_DOWN(&htim3)
```

- 计数范围 0–65535，读回按 `int16_t` 解释；跨越 0 点时自行累加。
- 机械编码器要加硬件滤波（RC）或在 CubeMX 里设 `Input Filter`。

## ADC

- 12 位，0–4095，参考电压通常 3.3 V；`V = raw * 3.3 / 4095`。
- ADC 时钟 ≤14 MHz（本配置 /6 = 12 MHz）。
- 采样时间越长越稳，高阻信号用 239.5 cycles。
- 引脚：ADC1_IN0–7 = PA0–PA7，IN8/9 = PB0/PB1；内部通道：温度 16、Vrefint 17。

单次轮询：

```c
HAL_ADC_Start(&hadc1);
if (HAL_ADC_PollForConversion(&hadc1, 10) == HAL_OK) {
  uint16_t raw = HAL_ADC_GetValue(&hadc1);
}
HAL_ADC_Stop(&hadc1);
```

多通道扫描 + DMA：

```c
HAL_ADC_Start_DMA(&hadc1, (uint32_t*)adc_buf, N);
// adc_buf 必须是 uint32_t 数组，每元素低 12 位有效
```

- 上电先校准：调用 `HAL_ADCEx_Calibration_Start(&hadc1)`。CubeMX 不同版本/HAL 版本生成的 `MX_ADC1_Init` 是否含校准并不一致，**看生成的代码**；没有就在初始化之后、首次转换之前自己加。
- 多通道扫描用 DMA 最稳，但不是唯一方案：逐通道轮询或每次 EOC 中断里读 `DR` 也能工作，前提是**在下一个转换结束前把数据读走**，否则 OVR 置位、旧值被覆盖。采样率高或通道多时优先 DMA。
- 参考电压不稳会直接反映到读数，USB 供电时建议加 LC 滤波或外部基准。
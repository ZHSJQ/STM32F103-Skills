# GPIO 与 EXTI

## 输出

```c
GPIO_InitTypeDef g = {0};
g.Pin = GPIO_PIN_13;
g.Mode = GPIO_MODE_OUTPUT_PP;   // 推挽输出
g.Pull = GPIO_NOPULL;
g.Speed = GPIO_SPEED_FREQ_LOW;  // 蓝板 LED 用 LOW 即可
HAL_GPIO_Init(GPIOC, &g);
HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_RESET); // 低电平点亮
```

- 蓝板 PC13 接 LED，**低电平点亮**，灌电流能力有限（约 3 mA），不要直接驱动电机或大功率 LED。
- 输出速度：`LOW` 适合 LED/继电器，`HIGH` 用于 SPI/高速信号；速度越高 EMI 越大。

## 输入

```c
g.Pin = GPIO_PIN_0;
g.Mode = GPIO_MODE_INPUT;
g.Pull = GPIO_PULLUP;   // 按键接地时用上拉
```

按键消抖在应用层做（10–20 ms），不要只靠硬件电容。

## 外部中断 EXTI

CubeMX：引脚设为 `GPIO_EXTIx`，`System Core → NVIC` 使能对应 `EXTI line x interrupt`。

```c
void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin)
{
  if (GPIO_Pin == GPIO_PIN_0) {
    // 只做置标志，耗时处理放主循环
  }
}
```

EXTI 线映射：`EXTI0 → PA0/PB0/PC0...` 同一编号只能选一个端口。F1 的 `AFIO` 时钟由 HAL 在 `HAL_GPIO_Init` 中按需开启，自己写寄存器时要 `__HAL_RCC_AFIO_CLK_ENABLE()`。

## 复用功能与重映射

- CubeMX 里把引脚设为对应外设信号（如 `USART1_TX`）即自动配置 AF。
- 手动改重映射：

```c
__HAL_RCC_AFIO_CLK_ENABLE();
__HAL_AFIO_REMAP_USART1_ENABLE();   // PA9/PA10 → PB6/PB7
```

- 常见重映射与 48 脚封装可用性（C8T6 的 LQFP48 只有 PA0–PA15、PB0–PB15、PC13–PC15，PD0/PD1 仅作晶振脚）：

| 外设 | 默认引脚 | 重映射引脚 | LQFP48 |
| --- | --- | --- | --- |
| USART1 | PA9 / PA10 | PB6 / PB7 | 可用 |
| USART2 | PA2 / PA3 | PD5 / PD6（仅 100/144 脚） | 不可用（无 PD5/PD6） |
| USART3 | PB10 / PB11 | PC10 / PC11（仅 64/100/144 脚）、PD8 / PD9（仅 100/144 脚） | 不可用（两组都没有） |
| I2C1 | PB6 / PB7 | PB8 / PB9 | 可用 |
| SPI1 | PA4–PA7 | PA15 / PB3 / PB4 / PB5 | 可用，需关 JTAG |
| TIM2 | PA0–PA3 | PA15 / PB3 / PB10 / PB11（全重映射） | 可用，需关 JTAG |
| TIM3 | PA6 / PA7 / PB0 / PB1 | PB4 / PB5 / PB0 / PB1（部分） | 可用，需关 JTAG |
| TIM3 | — | PC6–PC9（全重映射） | 不可用（无 PC6–PC9） |
| TIM4 | PB6–PB9 | PD12–PD15 | 不可用（无 PD12–PD15） |
| TIM1 | PA8–PA11 | PE9–PE14 | 不可用（无 PE 口） |

- 冲突提醒：USART1 重映射到 PB6/PB7 会和 I2C1 默认引脚重叠，两者不能同时用。
- 重映射是「换到另一组脚」，不是「两组脚都能用」；CubeMX 里选重映射后，原引脚会释放。

## JTAG/SWD 引脚

| 引脚 | 默认功能 | 释放条件 |
| --- | --- | --- |
| PA13 | SWDIO | 保留（调试用） |
| PA14 | SWCLK | 保留（调试用） |
| PA15 | JTDI | 关闭 JTAG：`__HAL_AFIO_REMAP_SWJ_NOJTAG()` |
| PB3 | JTDO | 同上 |
| PB4 | NJTRST | 同上 |

CubeMX 选 `SYS → Debug: Serial Wire` 会自动生成 `__HAL_AFIO_REMAP_SWJ_NOJTAG()`。若把 PA13/PA14 当普通 IO，会失去调试能力，需要连复位用 `connect under reset` 救回。

## 上电默认状态

- 复位后 GPIO 为浮空输入，外接 MOS/继电器要加上下拉，避免上电抖动。
- BOOT0 必须为 0 才从 Flash 启动；蓝板黄色跳线帽默认接 0。
- PC13–PC15 经内部电源开关供电，驱动能力只有约 3 mA，速度不超过 2 MHz，且不能当电流源（不能拉电流驱动 LED 阳极），只适合做小电流灌电流输出。
# I2C 与 SPI

## I2C 引脚

| 外设 | SCL / SDA | 重映射 | LQFP48 |
| --- | --- | --- | --- |
| I2C1 | PB6 / PB7 | PB8 / PB9 | 均可用 |
| I2C2 | PB10 / PB11 | — | 可用 |

- PB8/PB9 可用，但重映射后 PB6/PB7 释放；如果同时要 USART1 重映射到 PB6/PB7，注意别和 I2C1 默认脚冲突。
- I2C2 默认 PB10/PB11 与 USART3 默认脚重叠，同一项目里二者只能选一个。

- 必须外接上拉（常见 4.7 kΩ），F1 内部上拉太弱，不能当 I2C 上拉用。
- 100 kHz 标准模式、400 kHz 快速模式；长线或电容大时降速。
- HAL 的地址参数是 **8 位写地址**（7 位地址左移一位），例如 0x3C 的 OLED 传 `0x3C << 1`。

## 常用调用

```c
HAL_I2C_IsDeviceReady(&hi2c1, 0x3C << 1, 3, 100);
HAL_I2C_Mem_Write(&hi2c1, 0x3C << 1, reg, I2C_MEMADD_SIZE_8BIT, buf, len, 100);
HAL_I2C_Mem_Read (&hi2c1, 0x3C << 1, reg, I2C_MEMADD_SIZE_8BIT, buf, len, 100);
```

## F1 的 I2C 已知问题

F103 的 I2C 外设有历史 errata：总线异常后 `BUSY` 标志可能一直置位，`HAL_I2C_Master_Transmit` 直接返回 `HAL_BUSY` 或超时。

处理顺序：

1. 查上拉、供电、地线；示波器看 SCL/SDA 是否被拉死。
2. 软件复位 I2C：

```c
__HAL_RCC_I2C1_FORCE_RESET();
__HAL_RCC_I2C1_RELEASE_RESET();
HAL_I2C_DeInit(&hi2c1);
HAL_I2C_Init(&hi2c1);
```

3. 从机死锁时用 GPIO 模拟 9 个 SCL 时钟解锁总线，再切回 I2C。
4. 关键业务可改用软件 I2C，或选带 I2C 修复的新系列。

## SPI 引脚

| 外设 | SCK / MISO / MOSI | NSS | LQFP48 |
| --- | --- | --- | --- |
| SPI1 | PA5 / PA6 / PA7 | PA4 | 可用；重映射到 PA15/PB3/PB4/PB5 也可用，但需关 JTAG |
| SPI2 | PB13 / PB14 / PB15 | PB12 | 可用 |

- F103 SPI 最高约 18 MHz；先低速调试，通了再升。
- `NSS` 一般设为 `Software`，用普通 GPIO 控制片选，避免多从机冲突。
- 模式 0（CPOL=0, CPHA=0）最常见；接 Flash、屏幕按器件手册选。
- 全双工：`HAL_SPI_TransmitReceive(&hspi1, tx, rx, len, 100)`；只发不收也用这个或 `HAL_SPI_Transmit`。

## DMA 方向注意

- SPI1_RX = DMA1_Channel2，SPI1_TX = DMA1_Channel3。
- SPI2_RX = DMA1_Channel4，SPI2_TX = DMA1_Channel5。
- I2C1_TX = DMA1_Channel6，I2C1_RX = DMA1_Channel7。
- 通道选错不会报错，只会数据不来；见[DMA 映射](dma-irq.md)。

## 调试顺序

1. 先确认供电与地。
2. 用 `HAL_I2C_IsDeviceReady` / 读 ID 寄存器确认器件在线。
3. 再读配置寄存器，最后跑业务。
4. 逻辑分析仪抓一帧，比盲目改代码快。
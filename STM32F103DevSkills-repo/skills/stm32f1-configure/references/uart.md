# USART 配置

## 引脚

| 外设 | 默认引脚 | 重映射 | LQFP48 可用性 |
| --- | --- | --- | --- |
| USART1 | PA9 TX / PA10 RX | PB6 / PB7 | 重映射可用（与 I2C1 默认脚冲突） |
| USART2 | PA2 TX / PA3 RX | PD5 / PD6（仅 100/144 脚封装） | 重映射不可用，只能用默认脚 |
| USART3 | PB10 TX / PB11 RX | PC10 / PC11（仅 64/100/144 脚）；PD8 / PD9（仅 100/144 脚） | 重映射不可用，只能用默认脚 |

C8T6 是 48 脚封装，只有 PA0–PA15、PB0–PB15、PC13–PC15；PD5/PD6/PD8/PD9、PC10/PC11 都不存在，不要按 64/100 脚的数据手册选重映射。

USART1 在 APB2（72 MHz），USART2/3 在 APB1（36 MHz）。CubeMX 会自动算 BRR，改时钟后要重新生成。

## 基本参数

- 波特率 115200、8 数据位、1 停止位、无校验（8N1）最常见。
- 接收中断模式：`HAL_UART_Receive_IT(&huart1, buf, len)`，长度固定；不定长用 IDLE 中断或 `HAL_UARTEx_ReceiveToIdle_DMA`。
- 发送：`HAL_UART_Transmit(&huart1, (uint8_t*)s, len, 100)`；中断/DMA 版本不要在中断里阻塞等待。

## 中断接收

```c
uint8_t rx;
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance == USART1) {
    ring_push(rx);                       // 只入队，不做耗时处理
    HAL_UART_Receive_IT(&huart1, &rx, 1); // 重新挂接收
  }
}
```

## 空闲中断 + DMA 收不定长

```c
// 启动
HAL_UARTEx_ReceiveToIdle_DMA(&huart1, buf, sizeof(buf));

void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
  if (huart->Instance == USART1) {
    handle_frame(buf, Size);
    HAL_UARTEx_ReceiveToIdle_DMA(&huart1, buf, sizeof(buf));
  }
}
```

若 HAL 版本没有 `HAL_UARTEx_*`，用 `HAL_UART_Receive_DMA` + 手动开 `UART_IT_IDLE`，在 `USART1_IRQHandler` 里清 IDLE 标志并计算长度（注意清标志要在读 SR/DR 的顺序上正确操作）。

## printf 重定向

```c
int __io_putchar(int ch)
{
  HAL_UART_Transmit(&huart1, (uint8_t*)&ch, 1, HAL_MAX_DELAY);
  return ch;
}
```

- 打印浮点要加链接参数 `-u _printf_float`，否则 `%f` 输出为空。
- Keil 下勾选 `Use MicroLIB`；GCC 下确认 `syscalls.c` 里的 `_write` 指向 `__io_putchar`。
- 中断里不要 `printf`，阻塞会拖垮实时性。

## 常见故障

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 全是乱码 | 时钟/HSE_VALUE 不对 | 查 72 MHz 与 8 MHz 配置 |
| 只能收一次 | 回调里没重新挂接收 | 重新调用 `Receive_IT/DMA` |
| 偶发丢字节 | 溢出 ORE | 清 `ORE` 标志，提高优先级或改 DMA |
| 发送卡死 | 在中断里用阻塞发送 | 改 `Transmit_IT/DMA` |
| 接 RS485 无输出 | DE 引脚未控制 | 发送前后拉高/拉低 DE，留最后字节移出时间 |
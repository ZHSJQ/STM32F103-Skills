# 连接失败与救砖

## 连接失败排查顺序

1. **供电**：板子 3.3 V 正常，ST-Link 与板子共地；不要同时用 ST-Link 5V 和 USB 给板子供电。
2. **线序**：SWDIO→PA13、SWCLK→PA14、GND、3.3V；杜邦线过长或接触不良很常见。
3. **降速**：`freq=4000` 改 `freq=1000` 或 `freq=100`。
4. **复位连接**：勾 `Connect under reset`，或在 OpenOCD 里 `reset_config srst_only srst_nogate` 并手动按住复位。
5. **BOOT0**：接 3.3 V 进系统存储器启动，可绕过坏固件；正常运行时接回 0。
6. **读保护**：芯片被设了 Level 1 时，调试口不可读。

## 常见原因

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `No ST-LINK detected` | 驱动没装、USB 线只供电 | 装 ST-Link 驱动，换数据线 |
| `Error: init mode failed` | 程序把 SWD 引脚复用成普通 IO | connect under reset；或 BOOT0 拉高后擦除 |
| `unknown device` / ID 不对 | 兼容片、接线错 | 降速重试，核对 PA13/PA14 |
| 能连不能烧 | Flash 写保护（WRP） | 改选项字节解除，可能触发整片擦除，先确认数据能否丢 |
| 一烧就报校验失败 | 链接地址或芯片容量不符 | 查 `.ld` 与真实 Flash 大小 |

## 读保护与全片擦除

- **Level 1**：调试口不可读，解除时会**全片擦除**，用户数据与固件全部丢失。
- 命令：

```bash
STM32_Programmer_CLI -c port=SWD mode=UR -ob RDP=0xAA
```

- 执行前必须说明「会清空芯片」，得到确认再动手。
- 解除后要断电重新上电，再重新烧录。

## SWD 被禁用后的恢复

1. BOOT0 接 3.3 V，复位进入系统存储器启动模式。
2. 用 CubeProgrammer 连接（此时芯片不跑用户程序，SWD 可用）。
3. 全片擦除，BOOT0 接回 GND，重新烧录。
4. 如果仍然连不上，试 `Connect under reset` + 最低频率 + 短接线。

## 救砖边界

- 只是 Flash 内容被写坏：可通过 BOOT0 + 擦除恢复。
- 选项字节被改坏（如关掉复位引脚、改 boot 配置）：CubeProgrammer 的 `-ob` 恢复，风险更高。
- 硬件损坏（3.3 V 对地短路、晶振不起振）：软件手段无效，需要查电路。

## 烧录后不运行

| 现象 | 检查 |
| --- | --- |
| 完全无反应 | BOOT0 是否为 0、是否复位、供电是否正常 |
| 跑一下就停 | HardFault，转调试技能 |
| LED 不闪 | PC13 低电平点亮，代码是否翻转 |
| 串口无输出 | 波特率、TX/RX 是否接反、`HSE_VALUE` |
| 反复重启 | 看门狗未喂、电源跌落、`Error_Handler` 循环 |
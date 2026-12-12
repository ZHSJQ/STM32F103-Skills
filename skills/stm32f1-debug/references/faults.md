# 启动失败与 HardFault

## 先分清三类

| 现象 | 方向 |
| --- | --- |
| 上电完全没反应，SWD 也连不上 | 供电、BOOT0、SWD 引脚被复用 → 烧录/连接问题 |
| 能连上，复位后 PC 乱飞 | 启动文件、链接地址、向量表 |
| 运行一段时间进 HardFault | 空指针、越界、栈溢出、未对齐、非法指令 |

## 抓现场

```c
void hardfault_report(uint32_t *frame)
{
  volatile uint32_t cfsr  = SCB->CFSR;
  volatile uint32_t hfsr  = SCB->HFSR;
  volatile uint32_t mmfar = SCB->MMFAR;
  volatile uint32_t bfar  = SCB->BFAR;
  (void)cfsr; (void)hfsr; (void)mmfar; (void)bfar;
  // frame[0..7] = R0,R1,R2,R3,R12,LR,PC,xPSR
  while (1) { }
}
```

在 `HardFault_Handler` 里取 MSP/PSP 后调用它，或在 GDB 里 `bt` 看栈。M3 无 FPU，异常栈帧固定 8 个字。

关键寄存器：

- `SCB->CFSR`（0xE000ED28）：可配置错误状态
- `SCB->HFSR`（0xE000ED2C）：硬错误状态，`FORCED` 位表示由其他错误升级
- `SCB->MMFAR`（0xE000ED34）/ `BFAR`（0xE000ED38）：出错地址

## CFSR 位含义

| 位 | 名称 | 含义 |
| --- | --- | --- |
| 0 | IACCVIOL | 取指访问违规（跳到了无权限/无效地址） |
| 1 | DACCVIOL | 数据访问违规 |
| 3 | MUNSTKERR | 异常返回时出栈失败 |
| 4 | MSTKERR | 异常入栈失败（常见于栈溢出） |
| 7 | MMARVALID | MMFAR 有效 |
| 8 | IBUSERR | 取指总线错误（跳到 0xFFFFFFFF、擦除区） |
| 9 | PRECISERR | 精确数据总线错误 |
| 10 | IMPRECISERR | 不精确总线错误（写缓冲，难定位） |
| 11 | UNSTKERR | 出栈总线错误 |
| 12 | STKERR | 入栈总线错误 |
| 15 | BFARVALID | BFAR 有效 |
| 16 | UNDEFINSTR | 未定义指令 |
| 17 | INVSTATE | 非法状态（函数指针不是 Thumb 地址，LSB=0） |
| 18 | INVPC | 非法 PC |
| 19 | NOCP | 协处理器不存在（M3 无 FPU） |
| 24 | UNALIGNED | 非对齐访问 |
| 25 | DIVBYZERO | 除零（需开启） |

## 常见原因

| 现场 | 典型原因 |
| --- | --- |
| PC=0xFFFFFFFE / IBUSERR | 调用空函数指针，或跳转到未初始化地址 |
| INVSTATE | 函数指针指向 ARM 模式地址（缺少 Thumb 位） |
| STKERR + SP 接近 0x20005000 | 栈溢出（RAM 20 KiB，上限 0x20005000） |
| UNALIGNED | 结构体指针强转、DMA 缓冲区未对齐 |
| IMPRECISERR 无 BFAR | DMA 越界写、野指针写 |
| 一进中断就死 | 中断向量表偏移、ISR 未定义、栈不足 |
| 上电就死 | 启动文件型号不对、链接脚本 Flash/RAM 与芯片不符 |

## 定位手段

1. GDB `bt` + `info registers`，看 LR 判断是线程还是异常上下文。
2. 用 `arm-none-eabi-addr2line -e app.elf -f -C <PC>` 还原源码行。
3. 反汇编 `arm-none-eabi-objdump -d app.elf` 看出错指令。
4. 栈溢出：查 `_estack`、任务栈水位、`$sp` 与栈边界。
5. 野指针：在可疑缓冲区前后放哨兵，配 watchpoint。

## 启动相关检查

- `SystemInit` 是否把向量表设到 `0x08000000`（有 bootloader 时是偏移后的地址）。
- `startup_stm32f103xb.s` 是否与 `STM32F103xB` 宏、链接脚本容量一致。
- `HSE_VALUE` 与实际晶振一致，否则时钟不对但通常不会 HardFault。
- BOOT0=0，否则从系统存储器启动，用户程序不运行。
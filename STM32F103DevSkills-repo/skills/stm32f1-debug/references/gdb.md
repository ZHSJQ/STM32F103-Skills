# VS Code + OpenOCD + GDB

## launch.json（Cortex-Debug）

```json
{
  "name": "Debug (OpenOCD + ST-Link)",
  "type": "cortex-debug",
  "request": "launch",
  "servertype": "openocd",
  "cwd": "${workspaceFolder}",
  "executable": "${workspaceFolder}/build/Debug/app.elf",
  "configFiles": ["interface/stlink.cfg", "target/stm32f1x.cfg"],
  "device": "STM32F103C8",
  "runToEntryPoint": "main",
  "preLaunchTask": "build (cmake)"
}
```

- `executable` 换成实际工程名，路径错会表现为「启动即断开」。
- 需要看外设寄存器时加 `"svdFile": "${workspaceFolder}/.vscode/STM32F103.svd"`（SVD 从 ST 或 cmsis-svd 仓库获取）。
- 只想挂到正在运行的目标：`"request": "attach"`，并去掉 `runToEntryPoint`。

## 没装 OpenOCD 时用 ST-LINK GDB server

CubeCLT 自带 `ST-LINK_gdbserver`，Cortex-Debug 可以直接用它，不必额外装 OpenOCD：

```json
{
  "name": "Debug (ST-LINK GDB server)",
  "type": "cortex-debug",
  "request": "launch",
  "servertype": "stlink",
  "cwd": "${workspaceFolder}",
  "executable": "${workspaceFolder}/build/Debug/app.elf",
  "device": "STM32F103C8",
  "interface": "swd",
  "runToEntryPoint": "main"
}
```

首次使用若提示找不到 server，在 VS Code 设置里把 `cortex-debug.stlinkPath` 指到 CubeCLT 的 `STLink-gdb-server\bin`，或填写 `serverpath` 绝对路径。OpenOCD 与 ST-LINK GDB server 二选一即可，不要同时占用同一个探针。

## 手动起 server

```bash
openocd -f interface/stlink.cfg -f target/stm32f1x.cfg
# 另开终端
arm-none-eabi-gdb build/Debug/app.elf
```

```gdb
target extended-remote localhost:3333
monitor reset halt
load          # 会把 ELF 写进 Flash；只想看现场就别执行
break main
continue
```

`load` 是“重新下载固件再调试”的流程。要保留芯片里正在跑的故障现场，只做 `target extended-remote` + `monitor reset halt`（或直接 attach，不加 reset）后看寄存器、栈和内存，不要 `load`，否则现场被覆盖，问题可能再也复现不出来。

## 常用 GDB 命令

```gdb
info registers
bt
frame 3
info locals
p/x *(uint32_t*)0x40011004     // 直接读 USART1 寄存器
x/16wx 0x20000000              // 看 RAM
watch *(uint32_t*)0x20000010   // 写 watchpoint
monitor reset halt
monitor flash write_image erase app.elf
```

## 断点与优化

- `-Og -g3` 下断点最准；`-Os` 可能把变量优化没，改看寄存器或加 `volatile`。
- 中断里断点会打乱时序，高频中断用计数或 GPIO 翻转配合逻辑分析仪。
- 条件断点：`break foo if cnt > 100`。

## 观察点与内存

- 变量被莫名改写：对地址下 watchpoint，定位写入者。
- 栈溢出：看 `$sp` 是否越过任务栈边界。
- 数组越界：在数组前后放哨兵值，watchpoint 监控。

## 常见连接问题

| 现象 | 处理 |
| --- | --- |
| `Error: open failed` | OpenOCD 未启动或端口占用 |
| 断点不生效 | ELF 与固件不匹配，或地址在 Flash 只读区 |
| 程序跑飞 | 先 `monitor reset halt` 再单步 |
| 无法 halt | 低功耗模式或 SWD 被禁用，用 connect under reset |
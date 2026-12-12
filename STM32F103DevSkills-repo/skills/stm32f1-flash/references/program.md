# 用 CubeProgrammer / OpenOCD 下载

## 枚举探针

```bash
STM32_Programmer_CLI -l
```

`-l` 列出 DFU 与 ST-Link 接口下的探针及序列号；`-l` 后面不要再跟 `st-link`，那不是合法参数。老版 ST-LINK_CLI 才是 `-list`。

macOS 可用 `st-info --probe` / `st-flash`（Homebrew `stlink`）。若 `ioreg -p IOUSB -l -w0 | rg -i 'STM32 STLink'` 能看到 USB 设备而普通 `st-info --probe` 找不到探针，按权限策略重试只读 probe；确认目标系列、容量和电压后再写入。`STM32F1xx_MD` 表示中密度系列，不能单独证明 C8T6 完整料号。

Windows 默认路径：

```text
C:\Program Files\STMicroelectronics\STM32Cube\STM32CubeProgrammer\bin\STM32_Programmer_CLI.exe
```

## 连接

```bash
STM32_Programmer_CLI -c port=SWD freq=4000
```

输出里核对：ST-Link 序列号、Device ID、Flash 容量、电压。型号或容量不符时停止下载，先查接线。

多探针指定序列号：

```bash
STM32_Programmer_CLI -c port=SWD sn=<SN> freq=4000
```

## 下载 ELF/HEX（自带地址）

```bash
STM32_Programmer_CLI -c port=SWD freq=4000 -w build/Debug/app.elf -v -rst
```

- `-v` 校验，`-rst` 下载后复位运行。
- 退出码为 0 且日志显示校验成功才算完成。
- HEX 同理，直接替换文件名。

## 下载 BIN（需地址）

```bash
STM32_Programmer_CLI -c port=SWD freq=4000 -w app.bin 0x08000000 -v -rst
```

`0x08000000` 只在无 bootloader、链接到内部 Flash 起始时成立；有分区时按链接脚本改，并检查向量表偏移。

## OpenOCD 方式

```bash
openocd -f interface/stlink.cfg -f target/stm32f1x.cfg \
  -c "program build/Debug/app.elf verify reset exit"
```

- 只连不烧：`openocd -f interface/stlink.cfg -f target/stm32f1x.cfg`，另开 GDB。
- 板子是国产兼容片时，`target/stm32f1x.cfg` 一般仍可用；不行再试 `stm32f1x.cfg` 加 `-c "set FLASH_SIZE 0x10000"`。

## st-flash（可选）

```bash
st-flash --reset write build/Debug/app.bin 0x08000000
```

## 下载后验证

1. 复位后看 LED、串口输出、屏显。
2. 读回校验：`STM32_Programmer_CLI -c port=SWD -r32 0x08000000 0x100 dump.bin`（可选）。
3. 下载校验只证明存储内容，不证明时钟与引脚正确。

## 常见错误

| 日志 | 原因 |
| --- | --- |
| `No ST-LINK detected` | 驱动、线序、供电 |
| `Error: init mode failed` | 芯片被读保护、休眠或 SWD 被禁用 |
| `Verification failed` | 文件与地址不匹配、Flash 写保护 |
| `Dev target not supported` | CubeProgrammer 版本过旧 |
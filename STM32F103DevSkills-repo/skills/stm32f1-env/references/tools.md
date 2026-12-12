# 工具定位与版本

先查后装。每个工具都记录「能否执行、实际路径、版本」，不要假设在 PATH 里。

| 工具 | 检查命令 | 建议版本 | 用途 |
| --- | --- | --- | --- |
| STM32CubeMX | `STM32CubeMX --version`（GUI 里 Help → About 也可） | 6.11+ / 6.x | 生成 `.ioc` 与初始化代码 |
| arm-none-eabi-gcc | `arm-none-eabi-gcc --version` | 10.3 ~ 13.x | 编译、链接 |
| CMake | `cmake --version` | 3.22+ | CMake 工程 |
| Ninja | `ninja --version` | 1.10+ | CMake 生成器 |
| make | `make --version` | 4.x（Windows 用 mingw32-make） | Makefile 工程 |
| OpenOCD | `openocd --version` | 0.12+ | GDB server、烧录（需单独安装，CubeCLT 不含） |
| ST-LINK GDB server | `ST-LINK_gdbserver -h` 或看 CubeCLT 目录 | 随 CubeCLT | CubeCLT 自带，可替代 OpenOCD 调试 |
| STM32CubeProgrammer | `STM32_Programmer_CLI --version` | 2.1x | 烧录、选项字节、读保护 |
| ST-Link 驱动 | 设备管理器无黄色感叹号 | 最新 | SWD 连接 |

## Windows 常见安装位置

```text
C:\ST\STM32CubeCLT_1.15.0\GNU-tools-for-STM32\bin\arm-none-eabi-gcc.exe
C:\ST\STM32CubeCLT_1.15.0\CMake\bin\cmake.exe
C:\ST\STM32CubeCLT_1.15.0\Ninja\bin\ninja.exe
C:\ST\STM32CubeCLT_1.15.0\STLink-gdb-server\bin\        # ST-LINK_gdbserver.exe
C:\Program Files\STMicroelectronics\STM32Cube\STM32CubeProgrammer\bin\STM32_Programmer_CLI.exe
C:\Program Files\STMicroelectronics\STM32Cube\STM32CubeMX\STM32CubeMX.exe
```

STM32CubeCLT 一次提供 gcc、cmake、ninja、STM32CubeProgrammer、ST-LINK GDB server 和 SVD，但**不含 OpenOCD**。要用 OpenOCD 路线需另外安装（xPack OpenOCD、MSYS2 或系统包管理器），不要把 CubeCLT 目录当 OpenOCD 路径。

## macOS / Linux

```bash
# macOS (Homebrew)
brew install cmake ninja openocd
brew install --cask gcc-arm-embedded
# Linux
sudo apt install cmake ninja-build openocd gcc-arm-none-eabi
```

CubeMX、CubeProgrammer 从 ST 官网下载安装包；CubeProgrammer 的 CLI 在安装目录 `bin/` 下。

## PATH 与版本冲突

- 多个 gcc 版本共存时，`which -a arm-none-eabi-gcc` 查全部，确保 CMake 用的和命令行一致。
- CubeCLT 自带的工具链优先于系统旧版，避免 `arm-none-eabi-gcc` 版本过老导致 `-mcpu=cortex-m3` 之外的报错。
- Windows 路径含空格时，脚本与 `tasks.json` 中要加引号。

## 缺失判断

- 只有 CubeMX：能生成代码，不能编译。
- 有 gcc 无 cmake/ninja：可走 CubeMX 的 Makefile 方案。
- 有编译链无 OpenOCD：仍可用 CubeProgrammer 烧录；调试可改用 CubeCLT 自带的 ST-LINK GDB server（Cortex-Debug 的 `stlink` 模式），不是必须装 OpenOCD。
- 无 ST-Link 驱动：设备管理器出现未知设备，OpenOCD 报 `unable to find a matching CMSIS-DAP device` 或 `no ST-LINK detected`。

## macOS ST-Link 快速判断

`system_profiler` 的过滤输出可能漏掉设备。可用 `ioreg -p IOUSB -l -w0 | rg -i 'STM32 STLink'` 确认系统是否枚举 USB 设备；这不等于烧录进程已经获得访问权。若 `st-info --probe` 在普通权限下找不到探针但 IORegistry 有设备，按环境权限规则重试只读 probe，并分别记录 USB 枚举与工具探测结果。

若任务需要烧录且 `st-info` / `st-flash` 不存在，macOS Homebrew 可提供 `stlink`（`brew install stlink`）；只有在用户授权和环境策略允许安装时才安装。

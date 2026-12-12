# STM32F103DevSkills

> 本项目是个人整理的第三方技术资料，**与 STMicroelectronics 无关联，未获其背书**。文中参数以官方数据手册与参考手册为准，示例不保证适配所有板卡与兼容片；涉及烧录、选项字节、读保护等操作请自行确认风险。

面向 **STM32F103C8T6** 的七技能包，用 **STM32CubeMX + VS Code** 完成环境准备、工程创建、外设配置、固件开发、构建、烧录与调试。

基准配置：Cortex-M3、72 MHz、64 KiB Flash、20 KiB SRAM、LQFP48（常见 Blue Pill 蓝板，8 MHz 晶振）；CubeMX 6.x（6.11 起可直接生成 CMake 工程）、F1 HAL1、CMake/Ninja 或 Makefile、arm-none-eabi-gcc、OpenOCD、STM32CubeProgrammer。

内容中文为主，采用「简短入口 + 按场景选择的命令与 API 参考」，覆盖 Windows、Linux、macOS，裸机与 FreeRTOS。

修订版本：v0.2.0（2026-12-13），与 `plugin.json` 的 `version` 保持一致。仓库自带静态检查，改完跑 `python3 scripts/check_docs.py`。

## 与 STM32C5 技能包的关系

| 维度 | STM32C5 | STM32F103（本包） |
| --- | --- | --- |
| 内核 | Cortex-M33，144 MHz | Cortex-M3，72 MHz |
| 生成器 | CubeMX2，`.ioc2`，`cube mx` | 传统 CubeMX，`.ioc`，图形界面/脚本 |
| 驱动库 | HAL2（`hal_xxx_handle_t`） | HAL1（`XXX_HandleTypeDef`） |
| 初始化入口 | `mx_system_init()` | `HAL_Init` → `SystemClock_Config` → `MX_XXX_Init` |
| 工程构建 | CMake + Ninja | CMake + Ninja，或 Makefile |
| 时钟模型 | 含 PSI 等专用路径 | HSE 8 MHz × PLL9 = 72 MHz，APB1 36 MHz |

C5 包里的 PLL 公式、句柄类型、`cube mx` 命令、`.ioc2` 流程都不能直接搬到 F1。

## 安装

七个子目录必须整体安装，不能只复制 `SKILL.md`。

```bash
# 在仓库根目录执行，目标为你的工程根目录
project=/path/to/your/project
dest="$project/.agents/skills"
mkdir -p "$dest"
cp -R skills/stm32f1-* "$dest/"
```

客户端支持用户级技能目录时，也可以复制到对应目录；复制后重载客户端或新开会话，确认发现 7 个 `stm32f1-*` 技能。

Codex 插件方式（可选）：

```text
codex plugin marketplace add .
codex plugin add stm32f1-dev-skills@stm32f1-dev-skills
```

## 前置工具

- STM32CubeMX 6.11+（要直接生成 CMake 工程）或 6.x（用 Makefile）。
- STM32CubeCLT 1.15+，或独立安装 arm-none-eabi-gcc、CMake 3.22+、Ninja。
- OpenOCD 0.12+（VS Code 调试），或使用 CubeCLT 自带的 ST-LINK GDB server；STM32CubeProgrammer（烧录/选项字节）。
- VS Code + Cortex-Debug 扩展（官方 STM32 扩展亦可，二选一）。
- ST-Link V2 与目标板；FreeRTOS 工程需要对应中间件。

不要求全部在 PATH 中。先调用 `stm32f1-env`，按工具定位文档找到实际安装路径与版本。

## 七项能力

| 技能 | 用途 | 请求示例 |
| --- | --- | --- |
| [stm32f1-env](skills/stm32f1-env/SKILL.md) | 工具、版本、PATH、VS Code 扩展 | “检查我的 F103 编译和调试环境。” |
| [stm32f1-project](skills/stm32f1-project/SKILL.md) | 新建、接手、重新生成、目录与 VS Code 配置 | “新建 F103C8T6 工程，USART1 用 PA9/PA10。” |
| [stm32f1-configure](skills/stm32f1-configure/SKILL.md) | 引脚、72 MHz 时钟、外设、DMA/IRQ、RTOS | “PA8 输出 1 kHz PWM，不破坏现有代码。” |
| [stm32f1-firmware](skills/stm32f1-firmware/SKILL.md) | HAL1 API、回调、中断/DMA、移植、FreeRTOS | “USART1 用 DMA 空闲中断收不定长数据。” |
| [stm32f1-build](skills/stm32f1-build/SKILL.md) | CMake/Make、编译链接、ELF/map、占用 | “修一下 HSE 相关的编译错误并看 Flash 占用。” |
| [stm32f1-flash](skills/stm32f1-flash/SKILL.md) | ST-Link 识别、下载、校验、启动、读保护 | “把 ELF 烧到指定 ST-Link 的蓝板。” |
| [stm32f1-debug](skills/stm32f1-debug/SKILL.md) | Cortex-Debug/OpenOCD、HardFault、外设与 RTOS | “上电就进 HardFault，帮我定位。” |

## 三条工作流

1. **CubeMX 新建**：`env` → `project`（生成 `.ioc` 与代码）→ `configure`（改外设后重新生成）→ `firmware` → `build` → `flash`/`debug`。
2. **接手已有工程**：先只读识别 `.ioc`、启动文件、链接脚本和构建体系，保持原工具链；不要为了统一而整体重写。
3. **无 CubeMX 的手写工程**：保留现有初始化与构建，按 HAL1 接口维护；`.ioc` 不是必需品。

## 器件边界（易错项）

C8T6 是 LQFP48，写引脚前先过一遍这张表，避免照搬 64/100 脚型号的数据手册：

| 项 | 事实 |
| --- | --- |
| 可用端口 | PA0–PA15、PB0–PB15、PC13–PC15；PD0/PD1 仅作晶振脚 |
| 不存在的引脚 | PC0–PC12、PD2–PD15、PE 全部 |
| USART2 重映射 | PD5/PD6，**48 脚不可用** |
| USART3 重映射 | PC10/PC11、PD8/PD9，**均不可用** |
| TIM3 全重映射 | PC6–PC9，**不可用**；部分重映射 PB4/PB5 可用 |
| TIM4 重映射 | PD12–PD15，**不可用** |
| TIM1 重映射 | PE9–PE14，**不可用** |
| 定时器位宽 | TIM1/2/3/4 **全部 16 位**（32 位 TIM2 是 F4/F7） |
| SPI1 重映射 | PA15/PB3/PB4/PB5，可用但需关 JTAG |
| I2C1 重映射 | PB8/PB9，可用 |

## 适用条件

- 命令与参数基于 CubeMX 6.11+、STM32CubeF1 1.8.x（HAL 1.1.8 及以上）、OpenOCD 0.12、STM32CubeProgrammer 2.1x；代表型号 `STM32F103C8T6`。
- 引脚、时钟、Flash/RAM、DMA 通道必须与实际型号和板卡一致；示例不能替代原理图与数据手册。
- C8T6 标称 64 KiB Flash，部分兼容片实际 128 KiB；以实际读取结果为准，不要盲目改链接脚本。
- 构建成功、下载校验成功、板端功能正常是三个不同的完成状态，报告时要分开说。

## 变更记录

- **v0.2.0（2026-12-13）**：新增裸机闪灯模板 `assets/minimal-blink-cmake/` 与 `references/no-cubemx-blink.md`；补 macOS 下 USB 枚举与探针访问的区分；烧录完成标准拆成“校验 / 复位 / 板端观测”三条；构建对 HAL 宏的要求限定到 HAL 工程。
- **v0.1.1（2026-12-12）**：修正 CubeCLT 不含 OpenOCD、RAM 统计含 heap/stack、`STM32_Programmer_CLI -l` 用法、ADC 示例引脚、PC13 驱动能力；新增器件边界表与重映射可用性表。
- **v0.1.0（2026-12-12）**：从 STM32C5 技能包改写为 F103（`.ioc` + HAL1 + CubeMX 6.x + VS Code），建立七技能结构。

## 许可

MIT，版权主体 `STM32F103DevSkills contributors`。ST、Arm、FreeRTOS、OpenOCD 等名称与许可归各自权利人，本包不重新分发其二进制。

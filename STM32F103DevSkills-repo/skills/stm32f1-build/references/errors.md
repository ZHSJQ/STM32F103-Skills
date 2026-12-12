# 编译与链接错误

按第一条有效错误处理，后面的往往是连锁反应。

| 错误 | 原因 | 处理 |
| --- | --- | --- |
| `arm-none-eabi-gcc: command not found` | 工具链不在 PATH | 加到 PATH，或在 CMake 工具链文件里写绝对路径 |
| `CMake Error: Could not find toolchain file` | 路径或生成配置缺失 | 确认 `cmake/gcc-arm-none-eabi.cmake` 存在 |
| `No CMAKE_C_COMPILER could be found` | 编译器路径错误 | 重设 `CMAKE_C_COMPILER`，检查权限 |
| `stm32f1xx_hal.h: No such file` | 头文件路径缺失 | 检查 `Drivers/STM32F1xx_HAL_Driver/Inc` 与 include 路径 |
| `undefined reference to 'HAL_GPIO_Init'` | HAL 源文件没加入构建 | CMake 里补 `stm32f1xx_hal_gpio.c`，或 `HAL_MODULE_ENABLED` 开关 |
| `undefined reference to '_sbrk'/'_write'` | 缺 syscalls | 加 `--specs=nosys.specs`，或补 `syscalls.c` |
| `undefined reference to '_exit'` | newlib 依赖 | 同上；Keil 用 MicroLIB |
| `%f` 打印为空 | 未链接浮点 printf | 加 `-u _printf_float` |
| `region FLASH overflowed by N bytes` | 超出 64 KiB | 开 `-Os`、去未用模块、检查是否误把 128 KiB 代码塞进来 |
| `region RAM overflowed` | 超出 20 KiB | 减缓冲、调小 RTOS 堆、避免大局部数组 |
| `multiple definition of 'SystemInit'` | 启动文件或 system 文件重复 | 构建里只保留一份 |
| `undefined reference to 'main'` | 源文件未加入构建 | 检查 CMake/Makefile 的源文件列表 |
| `cannot find -lnosys` | 工具链不完整 | 换 CubeCLT 或完整 arm-none-eabi 工具链 |
| `warning: implicit declaration of function` | 缺头文件 | 补 include，不要靠隐式声明 |
| `HardFault` 但编译正常 | 运行期问题 | 转[调试技能](../../stm32f1-debug/SKILL.md) |

## 排查顺序

1. 完整重编：删 `build/` 后重新配置，排除陈旧对象文件。
2. 看第一条 error 的源文件和行号。
3. 查该文件是否在构建列表里、宏是否正确。
4. 查链接阶段缺的符号属于哪个 `.c`，把对应源文件加入构建。
5. 仍不行时用 `make V=1` / `cmake --build ... --verbose` 看实际命令与宏。

## 常见误判

- IDE 里报红但命令行能编译：IntelliSense 配置问题，不是构建错误。
- `size` 显示 text 很大：可能是 Debug 信息或未开 `--gc-sections`。
- 改了代码但现象不变：烧的还是旧 ELF，检查时间戳与下载路径。
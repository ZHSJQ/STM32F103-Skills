# 构建与产物

## CMake（CubeMX 6.11+ 生成）

```bash
cmake --list-presets
cmake --preset Debug
cmake --build --preset Debug -j
```

产物：

```text
build/Debug/<ProjectName>.elf
build/Debug/<ProjectName>.hex
build/Debug/<ProjectName>.bin
build/Debug/<ProjectName>.map
```

清理：`cmake --build --preset Debug --target clean`，或直接删 `build/`。

## Makefile（CubeMX 6.x）

```bash
make -j8          # 编译
make clean        # 清理
make -j8 V=1      # 看完整命令行
```

产物在 `build/`，文件名取 `Makefile` 里的 `TARGET`。

## 手动 CMake（没有 CubeMX 预设时）

```bash
cmake -S . -B build -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=cmake/gcc-arm-none-eabi.cmake \
  -DCMAKE_BUILD_TYPE=Debug
cmake --build build -j
```

工具链文件里应设置 `CMAKE_C_COMPILER arm-none-eabi-gcc`、`CMAKE_SYSTEM_NAME Generic`、`-mcpu=cortex-m3 -mthumb`。

## 关键编译参数

```text
-mcpu=cortex-m3 -mthumb
-Og -g3            # Debug
-Os                # Release
-ffunction-sections -fdata-sections
-Wl,--gc-sections
--specs=nano.specs --specs=nosys.specs
-u _printf_float   # 需要 printf("%f") 时
```

链接脚本：`-TSTM32F103C8Tx_FLASH.ld`；启动文件 `startup_stm32f103xb.s`。

## 检查产物

```bash
arm-none-eabi-size build/Debug/app.elf
arm-none-eabi-nm --size-sort -S build/Debug/app.elf | tail -20
arm-none-eabi-objdump -h build/Debug/app.elf
```

- Flash 占用 = `text + data`，要小于 64 KiB。
- RAM 占用 = `data + bss + heap + stack`（启动文件里 `_Min_Heap_Size`/`_Min_Stack_Size` 也算），合计要小于 20 KiB；`size` 只给出 `data + bss`，剩下两项要自己加。
- map 文件在 `build/Debug/*.map`，查最大符号和被丢弃的段。
- `.isr_vector` 必须在 `0x08000000` 起始；偏移说明链接脚本或 bootloader 配置有问题。

## 优化等级与实时性

- 调试期 `-Og`，发布 `-Os`；`-O3` 可能重排外设访问，导致时序问题。
- 中断服务函数和 DMA 缓冲区加 `volatile`，否则优化后可能被消除。
- 不要用 `-ffast-math` 做控制运算。

## 构建状态判定

| 状态 | 证据 |
| --- | --- |
| 编译通过 | 退出码 0，无 error |
| 链接通过 | 生成 ELF，`size` 正常 |
| 可烧录 | HEX/ELF 时间戳为本次构建 |
| 功能正常 | 板端实测，另说 |
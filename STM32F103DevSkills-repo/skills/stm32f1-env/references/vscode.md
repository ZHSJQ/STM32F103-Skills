# VS Code 配置

## 扩展

| 扩展 | ID | 作用 |
| --- | --- | --- |
| C/C++ | `ms-vscode.cpptools` | IntelliSense、跳转 |
| Cortex-Debug | `marus25.cortex-debug` | OpenOCD/GDB 调试 |
| CMake Tools（可选） | `ms-vscode.cmake-tools` | CMake 工程状态栏 |
| STM32 VS Code Extension（可选） | `stmicroelectronics.stm32-vscode-extension` | 官方一体化，含 CubeMX 导入与调试模板 |

官方扩展与 Cortex-Debug 二选一即可，同时装时注意别重复生成 `launch.json`。

## 工程内文件

在工程根目录建 `.vscode/`，放三份配置（模板见 `stm32f1-project/assets`）：

- `c_cpp_properties.json`：头文件路径、宏 `USE_HAL_DRIVER`、`STM32F103xB`、编译器路径。
- `tasks.json`：配置、编译、烧录任务。
- `launch.json`：Cortex-Debug + OpenOCD 调试。

## 关键设置

```json
{
  "C_Cpp.default.compilerPath": "arm-none-eabi-gcc",
  "C_Cpp.intelliSenseEngine": "default",
  "cortex-debug.openocdPath": "openocd",
  "cortex-debug.armToolchainPath": ""
}
```

`armToolchainPath` 留空表示用 PATH；CubeCLT 环境下也可以填到 `GNU-tools-for-STM32/bin`。

## IntelliSense 报红但能编译

1. 检查 `defines` 是否有 `STM32F103xB` 和 `USE_HAL_DRIVER`。
2. 检查 `includePath` 是否覆盖 `Drivers/STM32F1xx_HAL_Driver/Inc`、`Drivers/CMSIS/Device/ST/STM32F1xx/Include`、`Drivers/CMSIS/Include`。
3. 重新执行 `C/C++: Select IntelliSense Configuration` 或删掉 `.vscode/ipch` 缓存。
4. 用 clangd 时以 `compile_commands.json` 为准，CMake 工程加 `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`。

## 常见故障

- 调试启动即断开：`executable` 路径与实际 ELF 不符，或 `configFiles` 写成了相对路径。
- 找不到 `openocd`：在设置里填绝对路径。
- 断点灰掉：编译时没有 `-g`，或 `launch.json` 指向了旧 ELF。
- 串口监视：可用 `ms-vscode.vscode-serial-monitor` 或系统串口工具，注意波特率与 `HSE_VALUE` 一致。
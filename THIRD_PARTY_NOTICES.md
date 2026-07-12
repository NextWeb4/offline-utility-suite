# Third-party notices / 第三方声明

The project source is MIT licensed. Release binaries include the following runtime components:

本项目源码使用 MIT 许可证。发布的可执行文件包含以下运行时组件：

| Component | Version | License | Use |
|---|---:|---|---|
| Python | 3.12 | Python Software Foundation License | Runtime embedded by PyInstaller |
| PyInstaller bootloader | 6.21.0 | GPL-2.0-or-later with bootloader exception | Windows executable packaging |
| cryptography | 49.0.0 | Apache-2.0 OR BSD-3-Clause | PBKDF2 and AES-GCM implementation |
| Tk / Tcl | bundled with Python | Tcl/Tk license | Desktop GUI |
| tkinterdnd2 / tkDnD | 0.6.2 | MIT | Optional SRT drag-and-drop support |

Recovery-only tools (`pyinstxtractor-ng` and `xdis`) are not runtime dependencies and are not distributed in release assets. See `docs/OPEN_SOURCE_AUDIT.md`.

仅恢复阶段使用的 `pyinstxtractor-ng` 与 `xdis` 不属于运行依赖，也不会进入发布资产；详见 `docs/OPEN_SOURCE_AUDIT.md`。

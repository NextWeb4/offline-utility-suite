# Recovery notes / 恢复说明

## 中文

原始输入由三个 PyInstaller/Tkinter Windows EXE 和一个单文件 HTML 组成：

- `1.FolderLocker.exe`：Python 3.12，入口 `folder_locker_gui.py`，核心模块 `folder_locker.py`。
- `2.SRT_Dedupe 改.exe`：Python 3.13，入口 `srt_dedupe.py`，是带线程、编码检测、批处理进度与通用重复压缩的优化版。
- `2.SRT字幕去重工具.exe`：Python 3.12，入口 `srt_dedupe_tool.py`，是较早版本。
- `3.srt-editor.html`：无需构建的离线网页编辑器。

恢复方法：使用 PyInstaller 自带读取器和隔离环境中的 `pyinstxtractor-ng` 提取代码对象，再依据函数边界、常量、字节码、不变量和原程序行为重建可维护源码。Python 3.12 的 Folder Locker 容器格式做了双向兼容验证：旧代码创建的 V2 容器可由新代码读取，新代码创建的 V2 容器也可由旧代码读取。

两个 SRT EXE 属于同一工具的前后版本，因此干净发布版只保留优化后的统一实现 `srt-dedupe`，不会重复发布两个功能重叠的 EXE。HTML 编辑器保留原有交互并增加双语、作者信息及字幕文本 HTML 转义。

无法从字节码可靠恢复的内容包括原始注释、排版、部分局部变量名和开发过程历史；本仓库不宣称逐字节恢复原源码，而是以兼容格式、核心行为和回归测试为依据完成语义重建。

## English

The inputs were three PyInstaller/Tkinter Windows executables and one standalone HTML file. The two SRT executables were consecutive versions of the same tool, so the clean release keeps one consolidated, optimized `srt-dedupe` implementation.

PyInstaller readers and `pyinstxtractor-ng` in an isolated recovery environment were used to extract code objects. Maintainable source was reconstructed from function boundaries, constants, bytecode, invariants, and observed behavior. Folder Locker V2 containers were verified in both directions between the recovered original module and the new implementation.

Original comments, formatting, some local names, and development history cannot be recovered reliably from bytecode. This repository therefore documents a behaviorally tested semantic reconstruction, not a byte-for-byte claim of original-source recovery.

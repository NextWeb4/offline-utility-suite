# Offline Utility Suite

[中文](#中文说明) · [English](#english)

## 中文说明

### 项目简介

这是从作者遗失源码的 PyInstaller 成品与原始单文件网页中恢复、整理出的离线工具套件。仓库名选择 `offline-utility-suite`，因为它同时包含文件夹保护和 SRT 字幕处理，均可完全离线运行。

包含三个发布工具：

- **Folder Locker / 文件夹保险箱**：把文件夹复制到经过认证的 AES-256-GCM 加密容器；兼容旧版 `FOLDERLOCK1` 和 `FOLDERLOCK2` 容器。另提供明确标为“非加密”的 Windows/NTFS 快速 ACL 锁定。
- **SRT De-duplicator / SRT 字幕去重工具**：批量清理相邻重复行、同一行重复片段、跨字幕块重复和异常时间轴，并在发生修改前创建备份。
- **SRT·EDIT / SRT 字幕对照编辑器**：无需安装、双击即可离线使用的单 HTML 编辑器。

两个原始 SRT EXE 是同一程序的旧版和优化版，本仓库将它们合并为一个可维护的优化实现。恢复边界和证据见 [恢复说明](docs/RECOVERY_NOTES.md)。

### 功能特点

- 全部工具离线运行，不发送文件，不包含遥测或远程 API。
- 桌面应用与网页均有完整中英文切换；桌面语言保存在本机应用设置，网页语言保存在 `localStorage`。
- Folder Locker 使用 PBKDF2-HMAC-SHA256（600,000 次）派生密钥，采用 AES-256-GCM 分块认证加密；错误密码或损坏容器不会留下部分恢复目录。
- SRT 工具支持 UTF-8 BOM、UTF-8、GB18030、Big5 与 Latin-1 读取；有修改才写回并生成时间戳备份。
- 网页编辑器支持双文件对照、时间轴编辑与偏移、搜索、新增/删除、快捷键和导出；字幕文本在插入 DOM 前进行 HTML 转义。
- 所有发布资产附带 SHA256 校验文件。

### 安装方法

便携版无需安装：

1. 从 GitHub Release 下载单独的 EXE/HTML，或下载 `offline-utility-suite-v1.0.0-windows-x64.zip`。
2. ZIP 解压到任意可写目录。
3. 运行 `folder-locker.exe`、`srt-dedupe.exe`，或双击 `srt-editor.html`。

本项目不生成 MSI：三个工具都是便携程序，没有系统服务、驱动、文件关联或必须写入注册表的组件；引入安装器只会增加维护和误报风险。EXE 未进行数字签名，因为作者没有提供代码签名证书；请使用 `SHA256SUMS.txt` 校验下载文件。

### 使用方法

Folder Locker：选择源文件夹和输出 `.locked` 文件，输入两次密码并创建容器。程序为防止数据丢失会保留源文件夹；请先实际解密验证，再自行处理原件。忘记密码无法恢复加密内容。NTFS 快速锁定不是加密，仅适合临时隐藏/限制访问。

SRT 去重：加入一个或多个 `.srt` 文件，勾选处理规则后开始。只有实际变化时才在原文件旁创建 `*.bak-时间戳.srt` 并写回 UTF-8。

SRT 编辑器：先加载原文，可再加载对照字幕；编辑右栏、调整时间、搜索并导出 `_edited.srt`。

### 从源码运行

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m folder_locker.app
.\.venv\Scripts\python.exe -m srt_dedupe.app
```

网页无需命令，直接打开 `web/srt-editor.html`。

### 测试与打包说明

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

构建脚本先测试，再用 PyInstaller 生成两个 Windows x64 单文件 EXE，复制 HTML，创建便携 ZIP，最后生成 `release-assets/SHA256SUMS.txt`。构建产物与缓存均被 `.gitignore` 排除。

### 作者信息

- 作者：HaoXiang Huang
- 邮箱：didadida1688@gmail.com
- 主页：https://nextweb4.github.io/
- GitHub：https://github.com/NextWeb4

### License

项目源码使用 [MIT License](LICENSE)。发布二进制中的第三方组件与许可证见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## English

### Overview

Offline Utility Suite is a clean, maintainable recovery of the author's lost-source PyInstaller applications and standalone HTML editor. The name reflects the repository's two offline domains: folder protection and SRT subtitle processing.

It ships Folder Locker, SRT De-duplicator, and the standalone SRT·EDIT web editor. The two original SRT executables were older and optimized versions of the same application and are consolidated into one maintained implementation.

### Features

- Fully offline: no telemetry, remote API, upload, or background network request.
- Complete Chinese/English UI with persisted language preference.
- Authenticated AES-256-GCM folder containers with PBKDF2-HMAC-SHA256 key derivation and V1/V2 compatibility.
- Batch SRT cleanup with timestamped backups only when content changes.
- Standalone comparison editor with dual-file loading, search, timeline offset, editing, shortcuts, safe text rendering, and export.
- SHA256 checksums for every release asset.

### Installation

Download an individual EXE/HTML file or the Windows x64 portable ZIP from GitHub Releases. Extract the ZIP and run `folder-locker.exe`, `srt-dedupe.exe`, or open `srt-editor.html`.

No MSI is produced because these are portable tools with no service, driver, file association, or required registry state. The binaries are not digitally signed because no code-signing certificate is available; verify them with `SHA256SUMS.txt`.

### Usage

Folder Locker copies a selected folder into a `.locked` encrypted container and deliberately retains the source. Verify a real restore before deleting anything yourself. A forgotten password cannot be recovered. The advanced NTFS quick-lock mode is access-control obfuscation, not encryption.

SRT De-duplicator processes one or more `.srt` files with selected cleanup rules. It writes a timestamped backup next to a file only when the result differs.

SRT·EDIT loads an original file and, optionally, a comparison file. Edit the right column, adjust timing, search, and export an `_edited.srt` file.

### Run from source

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m folder_locker.app
.\.venv\Scripts\python.exe -m srt_dedupe.app
```

Open `web/srt-editor.html` directly; no server or build step is required.

### Testing and packaging

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

The build script tests first, creates two Windows x64 one-file executables with PyInstaller, copies the HTML editor, creates a portable ZIP, and writes `release-assets/SHA256SUMS.txt`.

### Author

- HaoXiang Huang
- didadida1688@gmail.com
- https://nextweb4.github.io/
- https://github.com/NextWeb4

### License

Source code is available under the [MIT License](LICENSE). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for packaged components.

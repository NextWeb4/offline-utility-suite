<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/English-0969da?style=flat-square" alt="English"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-c8102e?style=flat-square" alt="简体中文"></a>
  <a href="README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-8250df?style=flat-square" alt="日本語"></a>
</p>

# Offline Utility Suite

一个便携、双语的 Windows 工具套件，提供认证文件夹加密容器和实用 SRT 字幕清理/编辑功能；项目从作者早期成品和单文件 HTML 整理为可维护源码。

![最近提交](https://img.shields.io/github/last-commit/NextWeb4/offline-utility-suite?style=flat-square)
![仓库大小](https://img.shields.io/github/repo-size/NextWeb4/offline-utility-suite?style=flat-square)
![GitHub 星标](https://img.shields.io/github/stars/NextWeb4/offline-utility-suite?style=flat-square)
![Python 3.12 至 3.14](https://img.shields.io/badge/Python-3.12--3.14-3776AB?style=flat-square&logo=python&logoColor=white)
![MIT 许可证](https://img.shields.io/github/license/NextWeb4/offline-utility-suite?style=flat-square)

## 包含的工具

### Folder Locker / 文件夹保险箱

- 把文件夹复制到经过认证的 AES-256-GCM `.locked` 容器。
- 使用 PBKDF2-HMAC-SHA256 派生密钥，项目文档记录迭代次数为 600,000。
- 读取受支持的旧版 `FOLDERLOCK1` 和 `FOLDERLOCK2` 容器。
- 拒绝符号链接和不安全恢复路径，失败后删除未完成的恢复目录。
- 加密成功后保留源文件夹，用户必须实际恢复验证后再自行删除原件。
- 另有明确标注的 Windows/NTFS ACL 快速锁。快速锁只是权限控制和名称混淆，**不是加密**。

### SRT Subtitle De-duplicator / SRT 字幕去重工具

- 按所选规则批量处理一个或多个 `.srt` 文件。
- 删除块内相邻重复行、单行重复片段、后续重复字幕块，并可选删除异常时间轴尾段。
- 读取 UTF-8 BOM、UTF-8、GB18030、Big5 和 Latin-1。
- 以 UTF-8 写出，并且只在内容实际改变时创建时间戳 `*.bak-<time>.srt`。
- 通过 `tkinterdnd2` 支持可选拖放；组件不可用时仍可使用文件选择器。

### SRT·EDIT

- 位于 `web/srt-editor.html` 的独立单文件编辑器。
- 直接用浏览器打开，不需要服务端、安装、构建、CDN 或网络。
- 加载原字幕和可选对照字幕，编辑右栏，调整时间和偏移，搜索、新增/删除、使用快捷键，并导出 `_edited.srt`。
- 字幕文本写入 DOM 前会进行 HTML 转义。

所有工具均离线运行，不上传文件、不调用远程 API、不包含遥测，也不加载远程运行资源。

## 环境要求

- 打包桌面 EXE 和 NTFS 快速锁面向 Windows。
- 从源码运行需要 Python `>=3.12,<3.15`。
- `requirements.txt` 中的 `cryptography==49.0.0` 和 `tkinterdnd2==0.6.2`。
- 只有构建 Release EXE 时才需要 PyInstaller 6.21.0。

## 安装与运行

### 使用发布资产

从 [GitHub Release v1.0.0](https://github.com/NextWeb4/offline-utility-suite/releases/tag/v1.0.0) 下载需要的文件。

| 目标 | v1.0.0 资产 | 启动方式 |
| --- | --- | --- |
| 加密或恢复文件夹 | `folder-locker-v1.0.0-windows-x64.exe` | 在 Windows x64 上运行 EXE |
| 批量清理 SRT | `srt-dedupe-v1.0.0-windows-x64.exe` | 在 Windows x64 上运行 EXE |
| 对照和编辑字幕 | `srt-editor-v1.0.0.html` | 直接用浏览器打开 |
| 保存三个便携工具 | `offline-utility-suite-v1.0.0-windows-x64.zip` | 解压后选择需要的工具 |

请用 `SHA256SUMS.txt` 校验所选资产。EXE 未进行数字签名，可能触发未知发布者或杀毒软件警告。

### 从源码运行

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m folder_locker.app
.\.venv\Scripts\python.exe -m srt_dedupe.app
```

SRT·EDIT 直接打开 `web/srt-editor.html`。

## 工具用法

### Folder Locker

选择源文件夹和目标 `.locked` 文件，输入两次密码后创建容器。源文件夹不会被改动。请恢复到另一个目录并检查文件，再手动处理源文件夹。忘记密码后无法恢复。

高级快速锁标签会修改 NTFS 权限并混淆名称。管理员或所有者可能绕过它，相关元数据对恢复很重要。

### SRT 字幕去重工具

添加一个或多个 `.srt` 文件，至少选择一项清理规则，然后开始处理。每个文件独立失败。结果区会显示检测编码、处理前后块数、清理统计、备份路径和处理后校验。

默认规则删除每个字幕块内的相邻重复文本行。跨块去重会保留最早出现的字幕。

### SRT·EDIT

加载原字幕，可再加载对照字幕；编辑右侧字幕、调整时间、按需搜索，并导出编辑版。编辑器始终保持自包含和离线。

## 测试与验证

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python -m compileall -q src scripts tests
.\tests\run_ui_smoke.ps1
```

只有 CI 或没有交互式 Windows 桌面时才使用 `.\tests\run_ui_smoke.ps1 -SkipLaunch`。当前未发现独立 lint 或 format 命令。

测试覆盖 Folder Locker、SRT 核心清理、发布元数据和 Web 编辑器。恢复证据与边界见 `docs/RECOVERY_NOTES.md`；仓库现有验证记录见 `docs/TEST_REPORT.md`。

## 构建与发布

安装构建依赖并运行发布构建：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

构建脚本先测试和编译源码，再生成两个 Windows x64 单文件 EXE、复制 HTML 编辑器、创建便携 ZIP，最后生成 SHA256。

预期发布资产：

```text
release-assets\folder-locker-v1.0.0-windows-x64.exe
release-assets\srt-dedupe-v1.0.0-windows-x64.exe
release-assets\srt-editor-v1.0.0.html
release-assets\offline-utility-suite-v1.0.0-windows-x64.zip
release-assets\SHA256SUMS.txt
```

项目没有服务、驱动、文件关联或必须写入的注册表状态，因此不生成 MSI。EXE 未进行数字签名，请校验 `SHA256SUMS.txt`。

`.github/workflows/release.yml` 在 `v*` Tag 上使用 Python 3.12，安装 `requirements-dev.txt`，执行构建和 `run_ui_smoke.ps1 -SkipLaunch`，然后使用仓库 Token 创建或更新对应 GitHub Release。

## 项目结构

| 路径 | 职责 |
| --- | --- |
| `src/folder_locker/` | Tkinter Folder Locker 与加密/ACL 核心 |
| `src/srt_dedupe/` | Tkinter 批处理界面和 SRT 解析/清理核心 |
| `src/utility_suite/` | 共享应用身份和本机语言设置 |
| `web/srt-editor.html` | 自包含离线 SRT 对照编辑器 |
| `tests/` | 文件夹、字幕、发布、Web 编辑器和 GUI/包检查 |
| `scripts/build.ps1` | 测试、编译、PyInstaller、HTML 复制、ZIP 和 SHA256 流水线 |
| `resources/` | Folder Locker 和 SRT 去重工具的 Windows 版本资源 |
| `docs/` | 恢复说明、开源方案审计和测试报告 |

## 恢复边界与数据安全

本仓库是可维护的行为重建，不声称恢复遗失的注释、原始变量名或逐字节一致的源码。行为由测试和文档证据支撑。

- 不要提交原始二进制、提取中间物、本机路径、缓存、容器、恢复目录、SRT 备份或 Release 输出。
- 文件夹加密不会自动删除源文件夹；用户必须自行验证恢复。
- SRT 只有发生变化时才写入，并且先创建备份。
- HTML 编辑器必须保持自包含，并对不可信字幕文本进行转义。
- 未签名 PyInstaller EXE 可能触发 SmartScreen 或杀毒软件；正确版本元数据不等同于数字签名。

## 维护与贡献

- Folder Locker 行为保留在 `src/folder_locker/`，字幕清理保留在 `src/srt_dedupe/`，共享身份/设置保留在 `src/utility_suite/`，独立编辑器保留在 `web/srt-editor.html`；不要把核心规则移入 UI 回调。
- 修改容器/路径/ACL、SRT 编码/清理/备份或编辑器导入/转义/导出时，应增加针对性测试，然后运行 `unittest`、`compileall` 和适用的 UI/包冒烟。
- 修改重建行为、依赖或发布声明前，请阅读[恢复说明](docs/RECOVERY_NOTES.md)、[开源审计](docs/OPEN_SOURCE_AUDIT.md)和[测试报告](docs/TEST_REPORT.md)。
- 工具必须保持完全离线；文档事实变化时，同步更新三份 README、发布说明、第三方声明、版本资源、工作流和校验值。

## 作者

- HaoXiang Huang
- [didadida1688@gmail.com](mailto:didadida1688@gmail.com)
- <https://nextweb4.github.io/>
- <https://github.com/NextWeb4>

## 许可证

项目源码使用 [MIT License](LICENSE)。打包组件声明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)，包括 Python、PyInstaller Bootloader Exception、`cryptography`、Tcl/Tk 和 `tkinterdnd2`/tkDnD。

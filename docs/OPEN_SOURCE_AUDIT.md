# 开源方案与冲突审计

审计日期：2026-07-12。版本与维护时间来自 PyPI JSON 元数据；GitHub 集成当前无法连接，因此没有把 GitHub 星标数作为决策依据。

## 恢复工具候选

| 方案名称 | 来源 | 许可证 | 核心能力 | 优点 | 缺点 | 维护状态 | 与当前项目契合度 | 可能冲突点 | 是否采用 | 采用方式 |
|---|---|---|---|---|---|---|---|---|---|---|
| PyInstaller `CArchiveReader` / `pyi-archive_viewer` 6.20.0 | 本机 PyInstaller；上游 PyPI 6.21.0 | GPL-2.0-or-later + bootloader 分发例外 | 读取 CArchive/PYZ、列出和提取内容 | 已安装、与三个输入格式直接匹配、无需新增依赖 | 本机 Python 3.12 不能直接加载 3.13 marshal | 活跃，上游 6.21.0 于 2026-06-13 发布 | 高 | 仅作为开发工具；不得复制其源码进产品 | 采用 | 用于识别入口、提取 Python 3.12 代码对象和打包发布 EXE |
| pyinstxtractor-ng 2026.7.3 | PyPI，作者 extremecoders-re | GPL-3.0 | 跨 Python 版本提取 PyInstaller 包，依赖 xdis | 支持 Python 3.13 输入；2026-07-03 更新 | 固定依赖 pycryptodome 3.17 和 xdis 6.3.0；GPL 工具不适合嵌入 MIT 产品 | 活跃 | 高 | 工具许可证与产品许可证不同；旧版 pycryptodome 仅限恢复环境 | 采用 | 只作一次性恢复工具，不加入运行依赖、不分发、不复制代码 |
| xdis 6.3.0 | PyPI / rocky/python-xdis | GPL-2.0 | 跨版本 marshal 与字节码反汇编 | 可解析不同 Python 版本，pyinstxtractor-ng 已依赖 | 输出仍需人工语义重建；许可证不适合复制代码 | 活跃，2026-03-30 更新 | 中 | 只允许开发期使用 | 间接采用 | 由 pyinstxtractor-ng 使用，不加入产品依赖 |
| decompyle3 3.9.3 | PyPI / rocky/python-decompile3 | GPL-3.0 | Python 字节码反编译 | 能恢复部分旧版本源码结构 | 对 Python 3.12/3.13 不构成可靠方案；会增加工具链 | 2025-10-01 更新 | 低 | 输入版本不匹配，收益低于复杂度 | 不采用 | 不安装；改用反汇编、常量、原程序行为与回归测试重建 |
| uncompyle6 3.9.3 | PyPI / rocky/python-uncompyle6 | GPL-3.0 | Python 字节码反编译 | 对旧字节码覆盖广 | 对当前 3.12/3.13 输入支持不足 | 2025-09-29 更新 | 低 | 同上 | 不采用 | 不安装 |

## 部署与依赖冲突检查

| 检查项 | 结论 |
|---|---|
| 技术栈 | 三个 EXE 均为 PyInstaller/Tkinter；现有 Python 3.12 与重建、测试、打包兼容。Python 3.13 输入只在恢复阶段由跨版本工具解析。 |
| 目录结构 | 工具只读取用户提供的外部成品并输出到临时恢复目录，不改变 `src/`、`web/`、`tests/` 的职责。 |
| 运行方式 | 发布程序保持离线 Windows GUI；网页保持直接双击运行。恢复工具不会成为运行依赖。 |
| 构建方式 | 使用现有 PyInstaller；不引入 Electron、Node、Tauri 或服务端。 |
| 数据库 | 项目无数据库，不存在冲突。 |
| 配置系统 | 项目无环境变量或远程配置需求；构建元数据使用仓库内固定配置。 |
| 权限模型 | Folder Locker 的 ACL 模式仅限 Windows/NTFS，并保留加密容器模式；不得把 ACL 伪装描述为加密。 |
| 离线/联网边界 | 产品运行时不联网。PyPI 访问仅用于一次性工具审计/安装，不进入产品。 |
| 许可证 | 项目源码计划使用 MIT；GPL 恢复工具和 PyInstaller 仅在开发阶段执行，其源码不复制、二进制不随产品分发。PyInstaller bootloader 具有分发例外。 |
| 用户需求 | 方案支持从成品恢复功能、重新构建、添加双语 UI 与元数据；不伪造数字签名，不强制生成不受支持的 MSI。 |

## 最终采用范围

- 直接复用：PyInstaller 的成品格式读取与 Windows 打包能力；pyinstxtractor-ng 的跨版本提取能力。
- 只借鉴/验证：从反汇编中提取函数边界、不变量、常量、错误路径和 UI 行为。
- 不采用：把恢复工具加入产品依赖；依赖不支持 3.12/3.13 的自动反编译器；引入 Node/Electron；把旧 EXE 作为源码或仓库内容。
- 保留：现有 SRT 网页编辑器的离线单文件结构和交互能力；原工具的 SRT 去重选项、备份与校验思想；Folder Locker 的 AES-GCM 与安全路径检查。
- 替换：缺失源码、旧的单语 UI、无作者元数据的构建产物和不可复现的手工打包流程。
- 回滚：恢复工具只产生可删除的中间文件；产品实现由 Git 记录，任一模块可独立回退。若行为验证失败，不发布对应资产。

## 运行与构建依赖

| 方案名称 | 来源 | 许可证 | 核心能力 | 优点 | 缺点 | 维护状态 | 与当前项目的契合度 | 可能冲突点 | 是否采用 | 采用方式 |
|---|---|---|---|---|---|---|---|---|---|---|
| cryptography 49.0.0 | PyPI / pyca | Apache-2.0 OR BSD-3-Clause | PBKDF2、AES-GCM | 成熟、稳定、原 EXE 已使用 43.0.1 | 增加约数 MB 打包体积 | Production/Stable，2026-06-12 发布 | 高 | 不联网；许可证可与 MIT 组合 | 采用 | 直接替代不安全的自研密码学；固定版本并做容器兼容测试 |
| tkinterdnd2 0.6.2 | PyPI / Eliav2 | MIT | Tkinter 文件拖放 | 原 SRT EXE 已使用同系列库，API 小 | PyPI 分类仍为 Pre-Alpha；拖放不是核心功能 | 2026-07-05 发布 | 中 | 仅 SRT GUI 使用；缺失时源码运行仍可通过文件选择 | 采用 | 可选 UI 能力，PyInstaller 构建时显式收集资源 |
| PyInstaller 6.21.0 | PyPI / pyinstaller.org | GPL-2.0-or-later + bootloader exception | Windows 单文件 EXE | 与原程序技术栈一致、便携 | 未签名 one-file 程序可能被杀毒软件误报 | 2026-06-13 发布 | 高 | 不生成 MSI；构建输出不提交 Git | 采用 | 生成两个便携 EXE，许可证声明写入第三方说明 |
| Electron / Tauri | npm / crates.io | 多许可证 | 桌面壳与安装包 | 可做复杂网页 UI | 对现有 Tkinter/单 HTML 项目过重，增加运行时、构建和联网复杂度 | 活跃 | 低 | 与 KISS、离线和最小恢复范围冲突 | 不采用 | 保留 Python/Tkinter 与静态 HTML |

### 已处理的依赖冲突

最初把 `pyinstxtractor-ng` 安装到全局 Python 时，其固定依赖将 `pycryptodome` 降到 3.17，与本机 `ai-cloudscraper>=3.23.0` 冲突。已停止该部署、恢复全局 `pycryptodome 3.23.0`，并将恢复工具迁入被 Git 忽略的 `.recovery-venv`。隔离环境 `pip check` 无冲突；恢复工具未进入产品依赖。

## GitHub Actions 发布方案

- 采用官方 `actions/checkout@v4`、`actions/setup-python@v5` 与 Windows runner 预装的 GitHub CLI；两个官方 Action 均为 MIT，未引入第三方 Release Action。
- workflow 只在推送 `v*` tag 后联网下载固定 Python 依赖并上传 Release；产品运行时仍为完全离线。
- workflow 不需要仓库 Secret，使用 GitHub 自动提供、仅限当前 workflow 的 `github.token`，权限收敛为 `contents: write`。
- 回滚方式：删除或禁用 `.github/workflows/release.yml`；本地构建与 Release 资产不依赖 Actions。

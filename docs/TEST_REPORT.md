# v1.0.0 test report / 测试报告

Date / 日期：2026-07-12

## 输入与恢复证据

- 三个 Windows EXE 均识别为 PyInstaller/Tkinter：两份 Python 3.12，一份 Python 3.13；入口分别为 `folder_locker_gui.py`、`srt_dedupe.py` 和 `srt_dedupe_tool.py`。
- 静态编辑器识别为无构建、无服务端依赖的单 HTML/CSS/JavaScript 应用。
- 输入 EXE 原先没有 CompanyName、ProductName、FileVersion、ProductVersion 等版本资源；新构建已补齐。
- 用户列出的 `pythonw.exe` 是 Python 3.12.7 运行时，不是待恢复项目，未复制或上传。

## 自动测试

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

结果：19 tests passed。

覆盖 Folder Locker V1/V2、Unicode/嵌套/空目录、错误密码清理、安全路径、ACL 名称映射，以及 SRT 任意次数重复压缩、相邻/跨块去重、异常时间轴、非法块顺序、编号保留、按需备份、无变化跳过、发布元数据、双语和网页 HTML 转义。

## 原格式兼容验证

通过直接加载恢复出的原 Python 3.12 `folder_locker.pyc` 完成双向验证：原模块创建的 `FOLDERLOCK2` 容器由新模块成功恢复，新模块创建的容器也由原模块成功恢复。结果：`FORMAT_COMPATIBILITY_OK old->new and new->old`。

## 构建与启动

- PyInstaller 6.21.0 / Python 3.12.7 重新构建两个 Windows x64 one-file EXE。
- Release 中两个 EXE 与便携 ZIP 内两个 EXE 均真实启动并保持运行至少 4 秒，随后由测试脚本关闭。
- 烟雾测试最初发现 PyInstaller one-file 子进程残留；已按工作区内精确可执行路径清理父/子进程并回归验证，结束后无工作区应用进程残留。
- ZIP 成功解压，两个 EXE、HTML、README、LICENSE 与第三方声明完整。
- 本项目是便携工具，不生成 MSI，因此“安装包安装”不适用；验证项由“ZIP 解压后运行”替代。

## 网页浏览器验证

最终 Release HTML 在 Chromium for Testing 中以 `file://` 离线加载并验证：

- 语言按钮位于 1042px 默认视口内。
- 点击后语言为 `en`，`localStorage.srtEditorLanguage` 为 `en`，标题变为 `SRT Subtitle Comparison Editor`，按钮变为 `中文`。
- 新增字幕并应用 `+1.5s` 偏移后，时间为 `00:00:01.500–00:00:02.500`。
- 搜索命中 1 条，序列化结果包含编辑内容。
- 原文 `<b>Test` 以纯文本显示，`innerHTML` 不包含真实 `<b>` 标签。

## 作者、签名与校验

两个 EXE 均确认 CompanyName 为 HaoXiang Huang，FileVersion/ProductVersion 为 1.0.0，版权为 `Copyright © 2026 HaoXiang Huang`，Comments 包含邮箱和主页。Authenticode 状态为 `NotSigned`，没有伪造签名。

`SHA256SUMS.txt` 的四个条目已重新计算并逐一验证为 `ALL_SHA256_OK`。

## 已知限制

- 未在真实用户目录执行 NTFS ACL 锁定，以避免锁定用户数据；名称映射已自动测试，ACL 命令只在高级模式由用户主动触发。
- PyInstaller 警告仅涉及 Windows 上不存在或条件导入的 POSIX/JVM 模块，未发现产品运行所需模块缺失。
- EXE 未数字签名，Windows Defender 或 SmartScreen 可能提示未知发布者；Release 提供 SHA256 供校验。

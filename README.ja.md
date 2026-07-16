[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

# Offline Utility Suite

認証付きフォルダーコンテナと実用的な SRT 字幕の整理・編集を提供する、portable で二言語対応の Windows toolkit です。作者の以前のバイナリと standalone HTML から、保守可能なソースとして再構成されています。

![最終コミット](https://img.shields.io/github/last-commit/NextWeb4/offline-utility-suite?style=flat-square)
![リポジトリサイズ](https://img.shields.io/github/repo-size/NextWeb4/offline-utility-suite?style=flat-square)
![GitHub Stars](https://img.shields.io/github/stars/NextWeb4/offline-utility-suite?style=flat-square)
![Python 3.12 から 3.14](https://img.shields.io/badge/Python-3.12--3.14-3776AB?style=flat-square&logo=python&logoColor=white)
![MIT ライセンス](https://img.shields.io/github/license/NextWeb4/offline-utility-suite?style=flat-square)

## 収録ツール

### Folder Locker

- フォルダーを認証付き AES-256-GCM `.locked` コンテナへコピーします。
- PBKDF2-HMAC-SHA256 で鍵を導出し、既存ドキュメントに記録された反復回数は 600,000 回です。
- 対応する旧形式 `FOLDERLOCK1` と `FOLDERLOCK2` を読み込みます。
- symbolic link と危険な復元パスを拒否し、失敗時には不完全な復元先を削除します。
- 暗号化後も元フォルダーを残し、実際の復元確認後にユーザー自身が削除を判断します。
- 明確に区別された Windows/NTFS ACL quick lock もあります。quick lock は access control と名前難読化であり、**暗号化ではありません**。

### SRT Subtitle De-duplicator

- 選択した cleanup rule で複数の `.srt` を一括処理します。
- block 内の隣接重複行、1 行内の繰り返し、後続する重複 block、任意の異常 timeline tail を削除します。
- UTF-8 BOM、UTF-8、GB18030、Big5、Latin-1 を読み込みます。
- UTF-8 で保存し、内容が実際に変わる場合だけ timestamp 付き `*.bak-<time>.srt` を作ります。
- `tkinterdnd2` による任意の drag-and-drop があり、利用できない場合も file picker で動作します。

### SRT·EDIT

- `web/srt-editor.html` にある standalone single-file editor です。
- server、install、build、CDN、network なしでブラウザから直接開きます。
- 原文と任意の比較字幕を読み込み、右列編集、time/offset 調整、検索、追加/削除、shortcut、`_edited.srt` export を行います。
- 字幕テキストは DOM へ挿入する前に HTML escape します。

すべてのツールはオフラインで動作し、ファイル upload、remote API、telemetry、remote runtime asset はありません。

## 必要環境

- 配布 desktop EXE と NTFS quick-lock mode は Windows 向け
- ソース実行は Python `>=3.12,<3.15`
- `requirements.txt` の `cryptography==49.0.0` と `tkinterdnd2==0.6.2`
- release EXE をビルドする場合だけ PyInstaller 6.21.0

## ソースから実行

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m folder_locker.app
.\.venv\Scripts\python.exe -m srt_dedupe.app
```

SRT·EDIT は `web/srt-editor.html` を直接開きます。

## ツールの使い方

### Folder Locker

元フォルダーと出力 `.locked` を選び、パスワードを 2 回入力して作成します。元フォルダーは変更されません。別の場所へ復元して確認してから、元データの処理を手動で決めてください。パスワードを忘れると復元できません。

上級 quick-lock tab は NTFS 権限を変更し名前を難読化します。管理者や所有者は回避できる可能性があり、metadata は復旧に重要です。

### SRT Subtitle De-duplicator

1 つ以上の `.srt` を追加し、少なくとも 1 つの cleanup rule を選んで開始します。各ファイルは独立して失敗できます。結果には検出 encoding、処理前後 block 数、cleanup 統計、backup path、処理後 validation が表示されます。

既定 rule は各字幕 block 内の隣接重複行を削除します。cross-block cleanup は最初の字幕を残します。

### SRT·EDIT

原文字幕と任意の比較字幕を読み込み、右側の字幕を編集・時間調整し、必要に応じて検索して export します。常に self-contained かつ offline です。

## テストと検証

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python -m compileall -q src scripts tests
.\tests\run_ui_smoke.ps1
```

CI または対話 Windows desktop がない場合だけ `.\tests\run_ui_smoke.ps1 -SkipLaunch` を使います。独立した lint/format コマンドは見つかっていません。

テストは Folder Locker、SRT core cleanup、release metadata、Web editor を対象とします。復元証拠と限界は `docs/RECOVERY_NOTES.md`、既存の検証記録は `docs/TEST_REPORT.md` にあります。

## ビルドとリリース

build dependency を入れて release build を実行します。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

スクリプトは test と compile を先に行い、Windows x64 one-file EXE を 2 本作り、HTML editor をコピーし、portable ZIP と SHA256 を生成します。

想定される release asset：

```text
release-assets\folder-locker-v1.0.0-windows-x64.exe
release-assets\srt-dedupe-v1.0.0-windows-x64.exe
release-assets\srt-editor-v1.0.0.html
release-assets\offline-utility-suite-v1.0.0-windows-x64.zip
release-assets\SHA256SUMS.txt
```

service、driver、file association、必須 registry state がないため MSI は作りません。EXE はデジタル署名されていないので、`SHA256SUMS.txt` で確認してください。

`.github/workflows/release.yml` は `v*` tag で Python 3.12 を使い、`requirements-dev.txt` をインストールし、build と `run_ui_smoke.ps1 -SkipLaunch` を行い、repository token で該当 GitHub Release を作成または更新します。

## プロジェクト構成

| パス | 役割 |
| --- | --- |
| `src/folder_locker/` | Tkinter Folder Locker と暗号/ACL core |
| `src/srt_dedupe/` | Tkinter batch UI と SRT parse/cleanup core |
| `src/utility_suite/` | 共通アプリ識別情報とローカル言語設定 |
| `web/srt-editor.html` | self-contained offline SRT comparison editor |
| `tests/` | folder、subtitle、release、web editor、GUI/package check |
| `scripts/build.ps1` | test、compile、PyInstaller、HTML copy、ZIP、SHA256 |
| `resources/` | Folder Locker/SRT De-duplicator の Windows version resource |
| `docs/` | recovery notes、open-source audit、test report |

## 復元の境界とデータ安全性

このリポジトリは保守可能な動作再構成です。失われた comment、元の変数名、byte-for-byte 同一ソースを復元したとは主張しません。動作はテストと文書化された証拠で支えます。

- 元バイナリ、抽出中間物、ローカルパス、cache、container、復元先、SRT backup、release output を commit しないでください。
- フォルダー暗号化は元フォルダーを自動削除しません。復元はユーザー自身が確認します。
- SRT は変更がある場合だけ、先に backup を作ってから保存します。
- HTML editor は self-contained を維持し、不正な字幕テキストを escape します。
- 未署名 PyInstaller EXE は SmartScreen や antivirus の警告対象になり得ます。正しい version metadata はデジタル署名ではありません。

## 作者

- HaoXiang Huang
- [didadida1688@gmail.com](mailto:didadida1688@gmail.com)
- <https://nextweb4.github.io/>
- <https://github.com/NextWeb4>

## ライセンス

Project source は [MIT License](LICENSE) です。配布コンポーネントの通知は [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) にあり、Python、PyInstaller bootloader exception、`cryptography`、Tcl/Tk、`tkinterdnd2`/tkDnD を含みます。

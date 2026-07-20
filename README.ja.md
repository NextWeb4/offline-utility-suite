<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/English-0969da?style=flat-square" alt="English"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-c8102e?style=flat-square" alt="简体中文"></a>
  <a href="README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-8250df?style=flat-square" alt="日本語"></a>
</p>

# Offline Utility Suite

認証付きフォルダーコンテナと実用的な SRT 字幕の整理・編集を提供する、ポータブルで二言語対応の Windows ツール集です。作者が以前に作成したバイナリと独立版 HTML を基に、保守可能なソースとして再構成されています。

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
- シンボリックリンクと危険な復元パスを拒否し、失敗時には不完全な復元先を削除します。
- 暗号化後も元フォルダーを残し、実際の復元確認後にユーザー自身が削除を判断します。
- 明確に区別された Windows/NTFS ACL クイックロックもあります。クイックロックはアクセス制御と名前の難読化であり、**暗号化ではありません**。

### SRT Subtitle De-duplicator

- 選択した整理規則で複数の `.srt` を一括処理します。
- ブロック内の隣接する重複行、1 行内の繰り返し、後続する重複ブロック、任意で異常なタイムライン末尾を削除します。
- UTF-8 BOM、UTF-8、GB18030、Big5、Latin-1 を読み込みます。
- UTF-8 で保存し、内容が実際に変わる場合だけタイムスタンプ付き `*.bak-<time>.srt` を作ります。
- `tkinterdnd2` による任意のドラッグ＆ドロップに対応し、利用できない場合もファイル選択ダイアログで動作します。

### SRT·EDIT

- `web/srt-editor.html` にある独立型の単一ファイルエディターです。
- サーバー、インストール、ビルド、CDN、ネットワーク接続なしでブラウザから直接開きます。
- 原文と任意の比較字幕を読み込み、右列の編集、時刻/オフセット調整、検索、追加/削除、ショートカット操作、`_edited.srt` への書き出しを行います。
- 字幕テキストは DOM へ挿入する前に HTML エスケープします。

すべてのツールはオフラインで動作し、ファイルのアップロード、リモート API、テレメトリー、リモートの実行時アセットはありません。

## 必要環境

- 配布用デスクトップ EXE と NTFS クイックロックモードは Windows 向け
- ソース実行は Python `>=3.12,<3.15`
- `requirements.txt` の `cryptography==49.0.0` と `tkinterdnd2==0.6.2`
- リリース EXE をビルドする場合だけ PyInstaller 6.21.0

## インストールと実行

### リリースアセットを使う

[GitHub Release v1.0.0](https://github.com/NextWeb4/offline-utility-suite/releases/tag/v1.0.0) から必要なファイルを取得します。

| 目的 | v1.0.0 アセット | 起動方法 |
| --- | --- | --- |
| フォルダーの保護/復元 | `folder-locker-v1.0.0-windows-x64.exe` | Windows x64 で EXE を実行 |
| SRT の一括整理 | `srt-dedupe-v1.0.0-windows-x64.exe` | Windows x64 で EXE を実行 |
| 字幕の比較/編集 | `srt-editor-v1.0.0.html` | ブラウザで直接開く |
| 3 ツールをまとめて保存 | `offline-utility-suite-v1.0.0-windows-x64.zip` | 展開して必要なツールを選択 |

選択したアセットを `SHA256SUMS.txt` と照合してください。EXE はデジタル署名されていないため、不明な発行元やウイルス対策ソフトの警告が表示される場合があります。

### ソースから実行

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

上級者向けクイックロックタブは NTFS 権限を変更し、名前を難読化します。管理者や所有者は回避できる可能性があり、メタデータは復旧に重要です。

### SRT Subtitle De-duplicator

1 つ以上の `.srt` を追加し、少なくとも 1 つの整理規則を選んで開始します。各ファイルは独立して処理されるため、1 件の失敗が他のファイルを止めません。結果には検出した文字コード、処理前後のブロック数、整理統計、バックアップ先、処理後の検証結果が表示されます。

既定の規則は各字幕ブロック内の隣接する重複行を削除します。ブロックをまたぐ重複除去では、最初の字幕を残します。

### SRT·EDIT

原文字幕と任意の比較字幕を読み込み、右側の字幕を編集・時間調整し、必要に応じて検索して書き出します。常に自己完結型かつオフラインです。

## テストと検証

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python -m compileall -q src scripts tests
.\tests\run_ui_smoke.ps1
```

CI または対話可能な Windows デスクトップ環境がない場合だけ `.\tests\run_ui_smoke.ps1 -SkipLaunch` を使います。独立した lint/format コマンドは見つかっていません。

テストは Folder Locker、SRT コアの整理、リリースメタデータ、Web エディターを対象とします。復元の根拠と限界は `docs/RECOVERY_NOTES.md`、既存の検証記録は `docs/TEST_REPORT.md` にあります。

## ビルドとリリース

ビルド用依存関係をインストールしてリリースビルドを実行します。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

スクリプトは先にテストとコンパイル確認を行い、Windows x64 単一ファイル EXE を 2 本作成し、HTML エディターをコピーして、ポータブル ZIP と SHA256 を生成します。

想定されるリリース成果物：

```text
release-assets\folder-locker-v1.0.0-windows-x64.exe
release-assets\srt-dedupe-v1.0.0-windows-x64.exe
release-assets\srt-editor-v1.0.0.html
release-assets\offline-utility-suite-v1.0.0-windows-x64.zip
release-assets\SHA256SUMS.txt
```

サービス、ドライバー、ファイル関連付け、必須のレジストリ状態がないため MSI は作りません。EXE はデジタル署名されていないので、`SHA256SUMS.txt` で確認してください。

`.github/workflows/release.yml` は `v*` タグで Python 3.12 を使い、`requirements-dev.txt` をインストールして、ビルドと `run_ui_smoke.ps1 -SkipLaunch` を実行します。その後、リポジトリトークンで該当する GitHub リリースを作成または更新します。

## プロジェクト構成

| パス | 役割 |
| --- | --- |
| `src/folder_locker/` | Tkinter Folder Locker と暗号/ACL コア |
| `src/srt_dedupe/` | Tkinter 一括処理 UI と SRT 解析/整理コア |
| `src/utility_suite/` | 共通アプリ識別情報とローカル言語設定 |
| `web/srt-editor.html` | 自己完結型のオフライン SRT 比較エディター |
| `tests/` | フォルダー、字幕、リリース、Web エディター、GUI/パッケージ検査 |
| `scripts/build.ps1` | テスト、コンパイル確認、PyInstaller、HTML コピー、ZIP、SHA256 |
| `resources/` | Folder Locker/SRT De-duplicator の Windows バージョンリソース |
| `docs/` | 復元ノート、オープンソース監査、テストレポート |

## 復元の境界とデータ安全性

このリポジトリは保守可能な動作再構成です。失われたコメント、元の変数名、バイト単位で同一のソースを復元したとは主張しません。動作はテストと文書化された証拠で支えます。

- 元バイナリ、抽出中間物、ローカルパス、キャッシュ、コンテナ、復元先、SRT バックアップ、リリース出力をコミットしないでください。
- フォルダー暗号化は元フォルダーを自動削除しません。復元はユーザー自身が確認します。
- SRT は変更がある場合だけ、先にバックアップを作ってから保存します。
- HTML エディターは自己完結性を維持し、信頼できない字幕テキストをエスケープします。
- 未署名の PyInstaller EXE は SmartScreen やウイルス対策ソフトの警告対象になり得ます。正しいバージョンメタデータはデジタル署名ではありません。

## 保守とコントリビューション

- Folder Locker の処理は `src/folder_locker/`、字幕整理は `src/srt_dedupe/`、共通の識別情報と設定は `src/utility_suite/`、独立版エディターは `web/srt-editor.html` に置き、主要な規則を UI コールバックへ移さないでください。
- コンテナ・パス・ACL、SRT の文字コード・整理・バックアップ、エディターの読み込み・エスケープ・書き出しを変更する場合は、対象を絞ったテストを追加し、`unittest`、`compileall`、該当する UI/パッケージのスモークテストを実行します。
- 再構成した動作、依存関係、リリース上の説明を変更する前に、[復元ノート](docs/RECOVERY_NOTES.md)、[オープンソース監査](docs/OPEN_SOURCE_AUDIT.md)、[テストレポート](docs/TEST_REPORT.md)を確認してください。
- 各ツールの完全オフライン動作を維持し、文書化した事実が変わった場合は、3 言語の README、リリースノート、第三者ライセンス通知、バージョンリソース、ワークフロー、チェックサムを同期してください。

## 作者

- HaoXiang Huang
- [didadida1688@gmail.com](mailto:didadida1688@gmail.com)
- <https://nextweb4.github.io/>
- <https://github.com/NextWeb4>

## ライセンス

プロジェクトのソースは [MIT License](LICENSE) で提供されます。配布コンポーネントの通知は [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) にあり、Python、PyInstaller の bootloader exception、`cryptography`、Tcl/Tk、`tkinterdnd2`/tkDnD を含みます。

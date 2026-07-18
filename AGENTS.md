# AGENTS.md

## 1. Project structure

- `src/folder_locker/` owns the encrypted-container/ACL tool; `src/srt_dedupe/` owns the batch subtitle cleaner; `src/utility_suite/` owns shared identity and language settings only.
- `web/srt-editor.html` is a self-contained offline application and must not depend on Python, a server, build output, CDN, or remote assets.
- `tests/`, `scripts/`, `resources/`, and `docs/` own regression coverage, release automation, executable metadata, and recovery/dependency evidence.
- Original binaries and extraction intermediates are evidence only and must remain outside Git tracking.

## 2. Run commands

- Set `$env:PYTHONPATH='src'` and run `python -m folder_locker.app` or `python -m srt_dedupe.app`.
- Open `web/srt-editor.html` directly in a browser; do not introduce a server requirement.
- Every tool must remain offline: no remote API, telemetry, account, CDN, remote font, or background request.

## 3. Test commands

- Run `$env:PYTHONPATH='src'; python -m unittest discover -s tests -v`.
- Run `python -m compileall -q src scripts tests`.
- Run `.\tests\run_ui_smoke.ps1` for a local release; `-SkipLaunch` is allowed only where no interactive desktop exists.
- No lint/format command was found in the current repository; add and document one before claiming such a gate.

## 4. Build commands

- Build with `powershell -ExecutionPolicy Bypass -File scripts/build.ps1`; use `-Python <path>` only as supported by the script.
- The build must test first, then create two Windows x64 one-file EXEs, copy the HTML editor, build the portable ZIP, and generate SHA256 for every asset.
- Tag releases use `.github/workflows/release.yml`; keep local launch smoke stronger than the workflow's `-SkipLaunch` package validation.
- Do not add MSI output without an installer project and a documented compatibility/license/rollback decision.

## 5. Code style
- Keep the opening centered language badge row byte-for-byte identical across `README.md`, `README.zh-CN.md`, and `README.ja.md`; preserve the Shields URLs and native labels `English`, `简体中文`, and `日本語`.
- Keep the three README documents in the same section order with matching commands, paths, versions, links, images, numeric facts, and code fences; translate prose and headings naturally.
- Python uses UTF-8, four-space indentation, type hints, small functions, and centralized bilingual strings.
- Core parsing, cryptography, formats, and paths do not belong in Tkinter callbacks.
- The HTML editor remains single-file native HTML/CSS/JavaScript; language strings are centralized and preference stays in `localStorage`.
- Dependency changes require updates to both requirements files, `pyproject.toml`, third-party notices, open-source audit, packaging tests, and README.

## 6. Module boundaries

- `folder_locker/core.py` owns PBKDF2/AES-GCM, container versions, safe restore paths, symlink rejection, ACL, metadata, and rollback. `app.py` owns UI and background invocation only.
- Folder encryption retains the source and must authenticate/contain every restored file before completion. ACL quick lock remains explicitly non-encryption.
- `srt_dedupe/core.py` owns decoding, SRT parsing, adjacent/line/cross-block cleanup, timeline repair, renumbering, backup, and serialization. `app.py` only coordinates selected files/options and reports results.
- SRT processing writes only when changed and creates the timestamped backup first; each file failure remains isolated.
- `utility_suite/settings.py` stores language preference only; it must not store passwords, files, containers, subtitle lists, or secrets.
- `web/srt-editor.html` must escape subtitle text before DOM insertion and keep import/edit/offset/search/export behavior offline.

## 7. Prohibited changes

- Never commit secrets, personal paths, runtime settings, containers, restored data, SRT backups, original binaries, extraction artifacts, caches, build directories, or release assets.
- Never claim byte-for-byte source recovery, recovered comments, or original variable names; describe the repository as behavioral reconstruction.
- Never automatically delete/overwrite Folder Locker source data, weaken authenticated restoration, or describe ACL obfuscation as encryption.
- Never write changed SRT data without a backup or silently alter unchanged files.
- Never fake digital signatures or describe version metadata as signing.

## 8. Completion criteria

- Folder container/legacy/ACL/path/rollback tests, SRT encoding/cleanup/backup/timeline tests, Web editor contract tests, and release metadata tests pass.
- `unittest`, `compileall`, applicable UI launch smoke, ZIP/HTML structure, executable metadata, and checksums pass.
- The standalone editor still opens directly with no network and safely renders untrusted subtitle content.
- README/release notes retain recovery limits, offline boundary, forgotten-password, ACL limitation, SRT backup, unsigned-binary, and SHA256 warnings.
- Final reporting includes dependency, license, network, architecture, tests, recovery, and unresolved-risk changes.

## 9. Review criteria
- Confirm the three opening language badge rows are identical and render the labels inside SVG images rather than browser-translatable text.
- Compare all three README versions for matching facts, section order, commands, paths, links, images, numbers, and code fences.
- Review Folder Locker nonce/AAD, PBKDF2 parameters, container compatibility, path containment, symlinks, source retention, ACL recovery, and failure cleanup.
- Review SRT BOM/encoding fallback, CRLF, comma/dot milliseconds, empty/invalid blocks, repeated timecodes/text, backup ordering, renumbering, and no-change behavior.
- Review Web editor DOM escaping, dual-file alignment, time offsets, search, shortcuts, export encoding, localStorage, and absence of external resources.
- Review release assets against version resources, third-party notices, workflow tag/version, portable contents, unsigned status, and SHA256 coverage.

## 10. Common risks

- Behavioral reconstruction cannot reproduce unavailable original implementation details.
- Lost Folder Locker passwords cannot be recovered; ACL mode can be bypassed by privileged users.
- SRT files vary in encoding, line endings, timestamp syntax, invalid blocks, and duplication patterns.
- An HTML regression can introduce unsafe DOM insertion or a hidden network dependency.
- Unsigned PyInstaller executables may trigger SmartScreen or antivirus warnings.

"""Tkinter desktop interface for the recovered SRT de-duplication tool."""

from __future__ import annotations

import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from srt_dedupe.core import Options, ProcessStats, process_srt
from utility_suite.meta import APP_VERSION, AUTHOR, EMAIL, GITHUB, HOMEPAGE
from utility_suite.settings import load_language, save_language

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
except ImportError:  # Drag-and-drop is optional when running from source.
    DND_FILES = None
    TkinterDnD = None


TEXT = {
    "zh": {
        "title": "SRT 字幕去重工具",
        "choose": "选择 SRT 文件",
        "start": "开始处理",
        "clear_output": "清空输出",
        "clear_files": "清空列表",
        "options": "可选功能",
        "adjacent": "删除块内相邻重复文本行（默认）",
        "compress": "压缩同一行的重复内容（支持任意重复次数）",
        "cross": "跨字幕块去重：保留较早字幕，删除后续重复",
        "timeline": "删除异常时间轴尾段（大跳跃且超长）",
        "drop": "拖放 .srt 文件到这里，或点击“选择 SRT 文件”",
        "drop_disabled": "拖放组件不可用，请使用文件选择按钮",
        "selected": "已选择文件",
        "result": "处理结果",
        "ready": "就绪",
        "language": "English",
        "about": "关于",
        "remove": "删除选中",
        "processing": "处理中…",
        "already_processing": "正在处理中，请等待完成。",
        "no_files": "请先选择一个或多个 .srt 文件。",
        "no_options": "请至少勾选一个处理功能。",
        "done_status": "处理完成，共 {count} 个文件",
        "failed": "[失败] {name}\n原因：{error}",
        "skipped": "[跳过] {name}（无修改）\n编码：{encoding}",
        "completed": "[完成] {name}",
        "backup": "备份：{path}",
        "blocks": "字幕块：{old} → {new}",
        "stats": "块内去重 {adjacent}；行压缩 {compressed}；跨块删除 {cross}；异常时间轴删除 {timeline}；重新编号 {renumbered}",
        "verify": "校验：格式异常 {invalid}；重复文本种类 {duplicates}；疑似异常时间轴 {timeline}",
        "about_text": "SRT 字幕去重工具 v{version}\n\n作者：{author}\n邮箱：{email}\n主页：{home}\nGitHub：{github}\n\n离线运行；发布包未进行数字签名。",
    },
    "en": {
        "title": "SRT Subtitle De-duplicator",
        "choose": "Choose SRT files",
        "start": "Process",
        "clear_output": "Clear output",
        "clear_files": "Clear list",
        "options": "Cleanup options",
        "adjacent": "Remove adjacent duplicate lines within each block (default)",
        "compress": "Compress repeated content within one line (any repeat count)",
        "cross": "Remove duplicate subtitle blocks, keeping the earliest",
        "timeline": "Remove anomalous timeline tails (large jump and long duration)",
        "drop": "Drop .srt files here, or click “Choose SRT files”",
        "drop_disabled": "Drag-and-drop is unavailable; use the file chooser",
        "selected": "Selected files",
        "result": "Results",
        "ready": "Ready",
        "language": "中文",
        "about": "About",
        "remove": "Remove selected",
        "processing": "Processing…",
        "already_processing": "Processing is already in progress.",
        "no_files": "Choose one or more .srt files first.",
        "no_options": "Enable at least one cleanup option.",
        "done_status": "Finished {count} file(s)",
        "failed": "[Failed] {name}\nReason: {error}",
        "skipped": "[Skipped] {name} (no changes)\nEncoding: {encoding}",
        "completed": "[Completed] {name}",
        "backup": "Backup: {path}",
        "blocks": "Subtitle blocks: {old} → {new}",
        "stats": "Adjacent removed {adjacent}; line compressions {compressed}; cross-block removed {cross}; timeline removed {timeline}; renumbered {renumbered}",
        "verify": "Validation: invalid {invalid}; duplicate texts {duplicates}; suspicious timelines {timeline}",
        "about_text": "SRT Subtitle De-duplicator v{version}\n\nAuthor: {author}\nEmail: {email}\nHomepage: {home}\nGitHub: {github}\n\nRuns offline; release binaries are not digitally signed.",
    },
}


BaseTk = TkinterDnD.Tk if TkinterDnD is not None else tk.Tk


class SrtDedupeApp(BaseTk):
    def __init__(self) -> None:
        super().__init__()
        self.language = load_language("srt_dedupe")
        self.files: list[Path] = []
        self._processing = False
        self.remove_adjacent = tk.BooleanVar(value=True)
        self.compress_repeated = tk.BooleanVar(value=False)
        self.remove_cross = tk.BooleanVar(value=False)
        self.repair_time = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar()
        self.geometry("940x700")
        self.minsize(800, 580)
        self.configure(bg="#0f172a")
        self._configure_theme()
        self._build_ui()
        self._apply_language()

    def tr(self, key: str, **values: object) -> str:
        return TEXT[self.language][key].format(**values)

    def _configure_theme(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background="#0f172a", foreground="#e2e8f0")
        style.configure("TFrame", background="#0f172a")
        style.configure("Panel.TFrame", background="#182235")
        style.configure("TLabel", background="#0f172a", foreground="#e2e8f0")
        style.configure("TLabelframe", background="#0f172a", foreground="#e2e8f0")
        style.configure("TLabelframe.Label", background="#0f172a", foreground="#7dd3fc")
        style.configure("TCheckbutton", background="#0f172a", foreground="#e2e8f0")
        style.map("TCheckbutton", background=[("active", "#0f172a")])
        style.configure("TButton", padding=(11, 7))
        style.configure("Accent.TButton", background="#0284c7", foreground="#ffffff")
        style.map("Accent.TButton", background=[("active", "#0369a1")])
        style.configure("Horizontal.TProgressbar", background="#38bdf8", troughcolor="#1e293b")

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=14)
        root.pack(fill=tk.BOTH, expand=True)

        toolbar = ttk.Frame(root)
        toolbar.pack(fill=tk.X)
        self.choose_button = ttk.Button(toolbar, command=self.choose_files)
        self.choose_button.pack(side=tk.LEFT)
        self.start_button = ttk.Button(toolbar, style="Accent.TButton", command=self.run_processing)
        self.start_button.pack(side=tk.LEFT, padx=(8, 0))
        self.clear_output_button = ttk.Button(toolbar, command=self.clear_output)
        self.clear_output_button.pack(side=tk.LEFT, padx=(8, 0))
        self.clear_files_button = ttk.Button(toolbar, command=self.clear_files)
        self.clear_files_button.pack(side=tk.LEFT, padx=(8, 0))
        self.about_button = ttk.Button(toolbar, command=self.show_about)
        self.about_button.pack(side=tk.RIGHT)
        self.language_button = ttk.Button(toolbar, command=self.toggle_language)
        self.language_button.pack(side=tk.RIGHT, padx=(0, 8))

        self.options_frame = ttk.LabelFrame(root, padding=10)
        self.options_frame.pack(fill=tk.X, pady=(12, 8))
        self.option_buttons = [
            ttk.Checkbutton(self.options_frame, variable=self.remove_adjacent),
            ttk.Checkbutton(self.options_frame, variable=self.compress_repeated),
            ttk.Checkbutton(self.options_frame, variable=self.remove_cross),
            ttk.Checkbutton(self.options_frame, variable=self.repair_time),
        ]
        for index, button in enumerate(self.option_buttons):
            button.grid(row=index // 2, column=index % 2, sticky="w", padx=(0, 24), pady=3)

        self.drop_panel = tk.Frame(root, bg="#172033", highlightbackground="#334155", highlightthickness=1, height=76)
        self.drop_panel.pack(fill=tk.X, pady=(0, 8))
        self.drop_panel.pack_propagate(False)
        self.drop_label = tk.Label(self.drop_panel, bg="#172033", fg="#e2e8f0", font=("Segoe UI", 11))
        self.drop_label.pack(expand=True)
        if DND_FILES is not None:
            self.drop_panel.drop_target_register(DND_FILES)
            self.drop_panel.dnd_bind("<<Drop>>", self.on_drop_files)

        self.files_frame = ttk.LabelFrame(root, padding=8)
        self.files_frame.pack(fill=tk.BOTH, expand=False)
        list_wrap = ttk.Frame(self.files_frame)
        list_wrap.pack(fill=tk.BOTH, expand=True)
        self.files_listbox = tk.Listbox(
            list_wrap,
            height=6,
            bg="#020617",
            fg="#e2e8f0",
            selectbackground="#0369a1",
            selectforeground="#ffffff",
            relief=tk.FLAT,
            borderwidth=0,
            font=("Consolas", 10),
        )
        scrollbar = ttk.Scrollbar(list_wrap, orient=tk.VERTICAL, command=self.files_listbox.yview)
        self.files_listbox.configure(yscrollcommand=scrollbar.set)
        self.files_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.files_listbox.bind("<Button-3>", self._show_file_menu)
        self.file_menu = tk.Menu(self, tearoff=False)

        self.progress_bar = ttk.Progressbar(root, mode="determinate")
        self.result_frame = ttk.LabelFrame(root, padding=8)
        self.result_frame.pack(fill=tk.BOTH, expand=True, pady=(8, 0))
        self.output = tk.Text(
            self.result_frame,
            wrap=tk.WORD,
            height=12,
            bg="#020617",
            fg="#dbeafe",
            insertbackground="#ffffff",
            selectbackground="#0369a1",
            relief=tk.FLAT,
            padx=10,
            pady=10,
            font=("Consolas", 10),
        )
        self.output.pack(fill=tk.BOTH, expand=True)
        self.status_label = tk.Label(self, textvariable=self.status_var, bg="#111827", fg="#94a3b8", anchor="w", padx=10, pady=5)
        self.status_label.pack(fill=tk.X, side=tk.BOTTOM)

    def _apply_language(self) -> None:
        self.title(f"{self.tr('title')} v{APP_VERSION}")
        self.choose_button.configure(text=self.tr("choose"))
        self.start_button.configure(text=self.tr("start"))
        self.clear_output_button.configure(text=self.tr("clear_output"))
        self.clear_files_button.configure(text=self.tr("clear_files"))
        self.language_button.configure(text=self.tr("language"))
        self.about_button.configure(text=self.tr("about"))
        self.options_frame.configure(text=self.tr("options"))
        for button, key in zip(self.option_buttons, ("adjacent", "compress", "cross", "timeline"), strict=True):
            button.configure(text=self.tr(key))
        self.drop_label.configure(text=self.tr("drop") if DND_FILES is not None else self.tr("drop_disabled"))
        self.files_frame.configure(text=self.tr("selected"))
        self.result_frame.configure(text=self.tr("result"))
        if not self._processing:
            self.status_var.set(self.tr("ready"))
        self.file_menu.delete(0, tk.END)
        self.file_menu.add_command(label=self.tr("remove"), command=self._remove_selected_file)
        self.file_menu.add_command(label=self.tr("clear_files"), command=self.clear_files)

    def toggle_language(self) -> None:
        self.language = "en" if self.language == "zh" else "zh"
        save_language("srt_dedupe", self.language)
        self._apply_language()

    def show_about(self) -> None:
        messagebox.showinfo(
            self.tr("about"),
            self.tr("about_text", version=APP_VERSION, author=AUTHOR, email=EMAIL, home=HOMEPAGE, github=GITHUB),
            parent=self,
        )

    def choose_files(self) -> None:
        selected = filedialog.askopenfilenames(parent=self, title=self.tr("choose"), filetypes=[("SRT", "*.srt"), ("All", "*.*")])
        self.add_files([Path(item) for item in selected])

    def on_drop_files(self, event: object) -> None:
        paths = [Path(item) for item in self.tk.splitlist(getattr(event, "data", ""))]
        self.add_files([item for item in paths if item.suffix.lower() == ".srt"])

    def add_files(self, paths: list[Path]) -> None:
        existing = {path.resolve() for path in self.files}
        for path in paths:
            if path.exists() and path.resolve() not in existing:
                self.files.append(path.resolve())
                existing.add(path.resolve())
        self._refresh_files()

    def _refresh_files(self) -> None:
        self.files_listbox.delete(0, tk.END)
        for path in self.files:
            self.files_listbox.insert(tk.END, str(path))

    def _show_file_menu(self, event: tk.Event) -> None:
        index = self.files_listbox.nearest(event.y)
        if index >= 0:
            self.files_listbox.selection_clear(0, tk.END)
            self.files_listbox.selection_set(index)
            self.file_menu.tk_popup(event.x_root, event.y_root)

    def _remove_selected_file(self) -> None:
        selection = self.files_listbox.curselection()
        if selection:
            self.files.pop(selection[0])
            self._refresh_files()

    def clear_files(self) -> None:
        self.files.clear()
        self._refresh_files()

    def clear_output(self) -> None:
        self.output.delete("1.0", tk.END)

    def write_output(self, text: str) -> None:
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)

    def run_processing(self) -> None:
        if self._processing:
            messagebox.showinfo(self.tr("title"), self.tr("already_processing"), parent=self)
            return
        if not self.files:
            messagebox.showwarning(self.tr("title"), self.tr("no_files"), parent=self)
            return
        options = Options(
            self.remove_adjacent.get(),
            self.compress_repeated.get(),
            self.remove_cross.get(),
            self.repair_time.get(),
        )
        if not any((options.remove_adjacent_lines, options.compress_repeated_lines, options.remove_cross_block_duplicates, options.repair_time_anomalies)):
            messagebox.showwarning(self.tr("title"), self.tr("no_options"), parent=self)
            return
        self._processing = True
        self.status_var.set(self.tr("processing"))
        self.progress_bar.configure(maximum=len(self.files), value=0)
        self.progress_bar.pack(fill=tk.X, pady=(8, 0), before=self.result_frame)
        self.write_output("=" * 72)
        self.write_output(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        threading.Thread(target=self._process_in_thread, args=(list(self.files), options), daemon=True).start()

    def _process_in_thread(self, files: list[Path], options: Options) -> None:
        for index, path in enumerate(files, start=1):
            try:
                stats = process_srt(path, options)
                self.after(0, self._report_stats, path, stats)
            except Exception as error:  # Each file should fail independently.
                self.after(0, self.write_output, self.tr("failed", name=path.name, error=error))
            self.after(0, self.progress_bar.configure, {"value": index})
        self.after(0, self._processing_done, len(files))

    def _report_stats(self, path: Path, stats: ProcessStats) -> None:
        if stats.skipped_no_change:
            self.write_output(self.tr("skipped", name=path.name, encoding=stats.detected_encoding))
            return
        self.write_output(self.tr("completed", name=path.name))
        if stats.backup_path is not None:
            self.write_output(self.tr("backup", path=stats.backup_path))
        self.write_output(self.tr("blocks", old=stats.old_blocks, new=stats.new_blocks))
        self.write_output(self.tr("stats", adjacent=stats.removed_adjacent_lines, compressed=stats.compressed_repeated_lines, cross=stats.removed_cross_blocks, timeline=stats.removed_time_anomaly_blocks, renumbered=stats.renumbered_blocks))
        self.write_output(self.tr("verify", invalid=stats.invalid_blocks_after, duplicates=stats.duplicate_texts_after, timeline=stats.time_anomalies_after))
        self.write_output("-" * 72)

    def _processing_done(self, count: int) -> None:
        self._processing = False
        self.progress_bar.pack_forget()
        self.status_var.set(self.tr("done_status", count=count))


def main() -> None:
    app = SrtDedupeApp()
    app.mainloop()


if __name__ == "__main__":
    main()

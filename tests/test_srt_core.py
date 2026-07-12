from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from srt_dedupe.core import (
    Options,
    compress_repeated_whole_line,
    process_srt,
    process_text,
    split_blocks,
)


SAMPLE = """1
00:00:01,000 --> 00:00:03,000
Hello
Hello

2
00:00:04,000 --> 00:00:06,000
WorldWorldWorld

3
00:00:07,000 --> 00:00:09,000
Hello
"""


class SrtCoreTests(unittest.TestCase):
    def test_compresses_any_repeat_count(self) -> None:
        self.assertEqual(compress_repeated_whole_line("你好你好你好"), ("你好", 2))
        self.assertEqual(compress_repeated_whole_line("abcabcabcabcabc"), ("abc", 4))
        self.assertEqual(compress_repeated_whole_line("subtitle"), ("subtitle", 0))

    def test_all_cleanup_options_preserve_earliest_block(self) -> None:
        result, stats = process_text(
            SAMPLE,
            Options(
                remove_adjacent_lines=True,
                compress_repeated_lines=True,
                remove_cross_block_duplicates=True,
            ),
        )
        blocks = split_blocks(result)
        self.assertEqual(len(blocks), 2)
        self.assertIn("Hello\n", blocks[0] + "\n")
        self.assertNotIn("Hello\nHello", result)
        self.assertIn("World", blocks[1])
        self.assertNotIn("WorldWorld", blocks[1])
        self.assertEqual(stats.removed_adjacent_lines, 1)
        self.assertEqual(stats.compressed_repeated_lines, 2)
        self.assertEqual(stats.removed_cross_blocks, 1)
        self.assertEqual(stats.new_blocks, 2)

    def test_invalid_blocks_remain_in_original_position(self) -> None:
        text = """1
00:00:01,000 --> 00:00:02,000
First

NOTE
keep this block here

2
00:00:03,000 --> 00:00:04,000
Second
"""
        result, stats = process_text(text, Options(remove_adjacent_lines=True))
        self.assertLess(result.index("First"), result.index("NOTE"))
        self.assertLess(result.index("NOTE"), result.index("Second"))
        self.assertEqual(stats.invalid_blocks_after, 1)

    def test_numbering_is_unchanged_without_cross_block_deduplication(self) -> None:
        text = "5\n00:00:01,000 --> 00:00:02,000\nLine\n"
        result, stats = process_text(text, Options(remove_adjacent_lines=True))
        self.assertTrue(result.startswith("5\n"))
        self.assertEqual(stats.renumbered_blocks, 0)

    def test_time_anomaly_repair_removes_long_tail(self) -> None:
        text = """1
00:00:01,000 --> 00:00:03,000
Normal

2
00:10:00,000 --> 00:20:00,000
Broken tail
"""
        result, stats = process_text(text, Options(repair_time_anomalies=True))
        self.assertNotIn("Broken tail", result)
        self.assertEqual(stats.removed_time_anomaly_blocks, 1)

    def test_no_change_skips_write_and_backup(self) -> None:
        clean = "1\r\n00:00:01,000 --> 00:00:02,000\r\nClean\r\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "clean.srt"
            path.write_bytes(clean.encode("utf-8"))
            stats = process_srt(path, Options(remove_adjacent_lines=True))
            self.assertTrue(stats.skipped_no_change)
            self.assertIsNone(stats.backup_path)
            self.assertEqual(path.read_bytes(), clean.encode("utf-8"))

    def test_changed_file_creates_backup(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.srt"
            path.write_text(SAMPLE, encoding="utf-8")
            stats = process_srt(path, Options(remove_adjacent_lines=True))
            self.assertFalse(stats.skipped_no_change)
            self.assertIsNotNone(stats.backup_path)
            self.assertTrue(stats.backup_path.exists())
            self.assertNotIn("Hello\nHello", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

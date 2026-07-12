"""Core SRT parsing and de-duplication logic recovered from the original app."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

TIME_RE = re.compile(
    r"^(\d{2,}):(\d\d):(\d\d)[,.](\d\d\d)\s*-->\s*"
    r"(\d{2,}):(\d\d):(\d\d)[,.](\d\d\d)$"
)
ENCODING_CANDIDATES = ("utf-8-sig", "utf-8", "gb18030", "big5", "latin-1")


@dataclass(slots=True)
class Options:
    """Enabled cleanup operations."""

    remove_adjacent_lines: bool = True
    compress_repeated_lines: bool = False
    remove_cross_block_duplicates: bool = False
    repair_time_anomalies: bool = False


@dataclass(slots=True)
class ProcessStats:
    old_blocks: int = 0
    new_blocks: int = 0
    changed_blocks: int = 0
    removed_adjacent_lines: int = 0
    compressed_repeated_lines: int = 0
    removed_cross_blocks: int = 0
    removed_time_anomaly_blocks: int = 0
    renumbered_blocks: int = 0
    invalid_blocks_after: int = 0
    duplicate_texts_after: int = 0
    time_anomalies_after: int = 0
    backup_path: Path | None = None
    skipped_no_change: bool = False
    detected_encoding: str = ""


def normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def split_blocks(text: str) -> list[str]:
    """Split an SRT document while tolerating extra blank lines."""

    normalized = normalize_newlines(text).strip()
    if not normalized:
        return []
    return [block for block in re.split(r"\n{2,}", normalized) if block.strip()]


def detect_newline(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def parse_block(block: str) -> tuple[list[str], bool]:
    lines = normalize_newlines(block).split("\n")
    ok = len(lines) >= 3 and lines[0].strip().isdigit() and TIME_RE.match(lines[1].strip()) is not None
    return lines, ok


def content_key(lines: list[str]) -> str:
    return "\n".join(line.strip() for line in lines[2:]).strip()


def time_to_ms(time_line: str) -> tuple[int, int] | None:
    match = TIME_RE.match(time_line.strip())
    if match is None:
        return None
    sh, sm, ss, sms, eh, em, es, ems = map(int, match.groups())
    start = ((sh * 60 + sm) * 60 + ss) * 1000 + sms
    end = ((eh * 60 + em) * 60 + es) * 1000 + ems
    return start, end


def detect_encoding(raw: bytes) -> str:
    """Return the first practical encoding that can decode the whole file."""

    for encoding in ENCODING_CANDIDATES:
        try:
            raw.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
        return encoding
    return "latin-1"


def compress_repeated_whole_line(line: str) -> tuple[str, int]:
    """Compress a string made from the same unit repeated two or more times."""

    length = len(line)
    if length < 2:
        return line, 0
    for unit_length in range(1, length // 2 + 1):
        if length % unit_length:
            continue
        unit = line[:unit_length]
        repeat_count = length // unit_length
        if repeat_count >= 2 and unit * repeat_count == line:
            return unit, repeat_count - 1
    return line, 0


def clean_inside_block(
    lines: list[str], options: Options
) -> tuple[list[str], int, int, bool]:
    head = lines[:2]
    new_content: list[str] = []
    previous: str | None = None
    removed_adjacent = 0
    compressed_count = 0
    changed = False

    for line in lines[2:]:
        current = line
        if options.compress_repeated_lines:
            current, compressed = compress_repeated_whole_line(current)
            if compressed:
                compressed_count += compressed
                changed = True
        if options.remove_adjacent_lines and previous is not None and current == previous:
            removed_adjacent += 1
            changed = True
            continue
        new_content.append(current)
        previous = current
    return head + new_content, removed_adjacent, compressed_count, changed


def verify_blocks(blocks: list[str]) -> tuple[int, int]:
    invalid = 0
    keys: list[str] = []
    for block in blocks:
        lines, ok = parse_block(block)
        if not ok:
            invalid += 1
            continue
        key = content_key(lines)
        if key:
            keys.append(key)
    counts = Counter(keys)
    duplicate_texts = sum(1 for count in counts.values() if count > 1)
    return invalid, duplicate_texts


def is_time_anomaly(
    lines: list[str], previous_start: int | None, previous_end: int | None
) -> bool:
    current = time_to_ms(lines[1])
    if current is None:
        return False
    start, end = current
    duration = end - start
    if duration <= 0:
        return True
    very_long_duration = duration > 300_000
    long_duration_after_jump = False
    if previous_start is not None and previous_end is not None:
        jump_from_previous_start = start - previous_start
        gap_from_previous_end = start - previous_end
        long_duration_after_jump = (
            jump_from_previous_start > 120_000
            and gap_from_previous_end > 120_000
            and duration > 30_000
        )
    return very_long_duration or long_duration_after_jump


def count_time_anomalies(blocks: list[str]) -> int:
    count = 0
    previous_start: int | None = None
    previous_end: int | None = None
    for block in blocks:
        lines, ok = parse_block(block)
        if not ok:
            continue
        current = time_to_ms(lines[1])
        if current is None:
            continue
        if is_time_anomaly(lines, previous_start, previous_end):
            count += 1
            continue
        previous_start, previous_end = current
    return count


def process_text(text: str, options: Options) -> tuple[str, ProcessStats]:
    """Clean SRT text without touching the filesystem."""

    newline = detect_newline(text)
    trailing_newline = normalize_newlines(text).endswith("\n")
    blocks = split_blocks(text)
    stats = ProcessStats(old_blocks=len(blocks))

    entries: list[tuple[list[str] | str, bool]] = []
    for block in blocks:
        lines, ok = parse_block(block)
        if not ok:
            entries.append((block, False))
            continue
        cleaned, removed, compressed, changed = clean_inside_block(lines, options)
        stats.removed_adjacent_lines += removed
        stats.compressed_repeated_lines += compressed
        if changed:
            stats.changed_blocks += 1
        entries.append((cleaned, True))

    if options.repair_time_anomalies:
        previous_start: int | None = None
        previous_end: int | None = None
        kept: list[tuple[list[str] | str, bool]] = []
        for value, valid in entries:
            if not valid:
                kept.append((value, valid))
                continue
            lines = value if isinstance(value, list) else value.split("\n")
            current = time_to_ms(lines[1])
            if is_time_anomaly(lines, previous_start, previous_end):
                stats.removed_time_anomaly_blocks += 1
                continue
            kept.append((lines, True))
            if current is not None:
                previous_start, previous_end = current
        entries = kept

    if options.remove_cross_block_duplicates:
        seen: set[str] = set()
        kept = []
        for value, valid in entries:
            if not valid:
                kept.append((value, valid))
                continue
            lines = value if isinstance(value, list) else value.split("\n")
            key = content_key(lines)
            if key and key in seen:
                stats.removed_cross_blocks += 1
                continue
            if key:
                seen.add(key)
            kept.append((lines, True))
        entries = kept

    rendered: list[str] = []
    number = 0
    for value, valid in entries:
        if not valid:
            rendered.append(str(value))
            continue
        lines = value if isinstance(value, list) else value.split("\n")
        if options.remove_cross_block_duplicates:
            number += 1
            if lines[0].strip() != str(number):
                stats.renumbered_blocks += 1
            lines = [str(number)] + lines[1:]
        rendered.append("\n".join(lines))

    result = "\n\n".join(rendered)
    if trailing_newline and result:
        result += "\n"
    result = result.replace("\n", newline)

    final_blocks = split_blocks(result)
    stats.new_blocks = len(final_blocks)
    stats.invalid_blocks_after, stats.duplicate_texts_after = verify_blocks(final_blocks)
    stats.time_anomalies_after = count_time_anomalies(final_blocks)
    return result, stats


def process_srt(path: Path, options: Options) -> ProcessStats:
    """Clean one SRT file in place, making a timestamped backup on change."""

    raw = path.read_bytes()
    encoding = detect_encoding(raw)
    text = raw.decode(encoding)
    result, stats = process_text(text, options)
    stats.detected_encoding = encoding
    result_bytes = result.encode("utf-8")

    if raw.rstrip(b"\r\n") == result_bytes.rstrip(b"\r\n"):
        stats.skipped_no_change = True
        return stats

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = path.with_name(f"{path.stem}.bak-{timestamp}{path.suffix}")
    backup_path.write_bytes(raw)
    path.write_bytes(result_bytes)
    stats.backup_path = backup_path
    return stats

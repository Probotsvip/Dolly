#!/usr/bin/env python3
# ============================================================================
# Copyright © 2026 Jay (@INNOCENT_FUCKER)
# Brand / Network: Notty Bots (@Notty_Bots)
#
# Created & Developed by: Jay | https://t.me/INNOCENT_FUCKER
# Official Channel: https://t.me/Notty_Bots
#
# This source code is proprietary and made publicly visible for viewing
# and learning purposes only. All rights reserved.
#
# You may NOT, without prior written permission from the author:
#   - Copy, redistribute, republish, or resell this code (in whole or part)
#   - Rebrand it or present it as your own work
#   - Remove, edit, hide, or replace these author/brand credits
#   - Use it in any commercial or public bot/service
#
# Any permitted use or modification must retain this notice and the
# original author/brand credits in every file.
#
# Violation may result in DMCA takedown and legal action.
#
# Created by Jay | @INNOCENT_FUCKER
# Powered by Notty Bots | @Notty_Bots
# ============================================================================

import os
import re
import sys
import argparse

# Define the exact header and footer blocks per comment syntax

HASH_HEADER = """# ============================================================================
# Copyright © 2026 Jay (@INNOCENT_FUCKER)
# Brand / Network: Notty Bots (@Notty_Bots)
#
# Created & Developed by: Jay | https://t.me/INNOCENT_FUCKER
# Official Channel: https://t.me/Notty_Bots
#
# This source code is proprietary and made publicly visible for viewing
# and learning purposes only. All rights reserved.
#
# You may NOT, without prior written permission from the author:
#   - Copy, redistribute, republish, or resell this code (in whole or part)
#   - Rebrand it or present it as your own work
#   - Remove, edit, hide, or replace these author/brand credits
#   - Use it in any commercial or public bot/service
#
# Any permitted use or modification must retain this notice and the
# original author/brand credits in every file.
#
# Violation may result in DMCA takedown and legal action.
#
# Created by Jay | @INNOCENT_FUCKER
# Powered by Notty Bots | @Notty_Bots
# ============================================================================"""

HASH_FOOTER = """# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================"""

C_STYLE_HEADER = """/*
============================================================================
Copyright © 2026 Jay (@INNOCENT_FUCKER)
Brand / Network: Notty Bots (@Notty_Bots)

Created & Developed by: Jay | https://t.me/INNOCENT_FUCKER
Official Channel: https://t.me/Notty_Bots

This source code is proprietary and made publicly visible for viewing
and learning purposes only. All rights reserved.

You may NOT, without prior written permission from the author:
  - Copy, redistribute, republish, or resell this code (in whole or part)
  - Rebrand it or present it as your own work
  - Remove, edit, hide, or replace these author/brand credits
  - Use it in any commercial or public bot/service

Any permitted use or modification must retain this notice and the
original author/brand credits in every file.

Violation may result in DMCA takedown and legal action.

Created by Jay | @INNOCENT_FUCKER
Powered by Notty Bots | @Notty_Bots
============================================================================
*/"""

C_STYLE_FOOTER = """/*
============================================================================
End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
Unauthorized copying, rebranding or removal of credits is prohibited.
https://t.me/Notty_Bots
============================================================================
*/"""

HTML_HEADER = """<!--
============================================================================
Copyright © 2026 Jay (@INNOCENT_FUCKER)
Brand / Network: Notty Bots (@Notty_Bots)

Created & Developed by: Jay | https://t.me/INNOCENT_FUCKER
Official Channel: https://t.me/Notty_Bots

This source code is proprietary and made publicly visible for viewing
and learning purposes only. All rights reserved.

You may NOT, without prior written permission from the author:
  - Copy, redistribute, republish, or resell this code (in whole or part)
  - Rebrand it or present it as your own work
  - Remove, edit, hide, or replace these author/brand credits
  - Use it in any commercial or public bot/service

Any permitted use or modification must retain this notice and the
original author/brand credits in every file.

Violation may result in DMCA takedown and legal action.

Created by Jay | @INNOCENT_FUCKER
Powered by Notty Bots | @Notty_Bots
============================================================================
-->"""

HTML_FOOTER = """<!--
============================================================================
End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
Unauthorized copying, rebranding or removal of credits is prohibited.
https://t.me/Notty_Bots
============================================================================
-->"""

SKIP_DIRS = {
    ".git",
    "__pycache__",
    "venv",
    "env",
    ".venv",
    "node_modules",
    "scratch",
    "downloads",
    "cache",
    ".system_generated",
}

SKIP_EXTENSIONS = {
    ".json",
    ".png",
    ".jpg",
    ".jpeg",
    ".ttf",
    ".woff",
    ".woff2",
    ".ico",
    ".session",
    ".session-journal",
    ".tar",
    ".gz",
    ".zip",
    ".pyc",
    ".gitkeep",
    ".txt",  # Netscape cookies or requirements or log
}

SKIP_FILES = {
    "LICENSE",
    "README.md",
    "app.json",
    "cookies.txt",
    "requirements.txt",
    "log.txt",
    ".dockerignore",
    ".gitignore",
    ".env",
}

IDEMPOTENT_HEADER_KEY = "Copyright © 2026 Jay"
IDEMPOTENT_FOOTER_KEY = "End of file | © 2026 Jay"


def get_syntax_for_file(filepath: str):
    filename = os.path.basename(filepath)
    ext = os.path.splitext(filename)[1].lower()

    if filename in ["Dockerfile", "Procfile", "setup", "start", "gemini", "_init.py_", "sample.env", ".env.example"]:
        return "hash"
    if ext in [".py", ".py_", ".sh", ".yml", ".yaml", ".toml"]:
        return "hash"
    if ext in [".js", ".ts", ".css", ".sql"]:
        return "c_style"
    if ext in [".html", ".xml"]:
        return "html"
    return None


def strip_old_header(content: str) -> tuple[str, str]:
    """
    Extracts shebang / encoding line, and removes old copyright placeholder block.
    Returns (prefix, remaining_content).
    """
    lines = content.splitlines(keepends=True)
    if not lines:
        return "", ""

    prefix_lines = []
    idx = 0

    # 1. Shebang check
    if lines[idx].startswith("#!"):
        prefix_lines.append(lines[idx])
        idx += 1

    # 2. Encoding check
    if idx < len(lines) and (
        "coding:" in lines[idx] or "coding=" in lines[idx] or "-*- coding:" in lines[idx]
    ):
        prefix_lines.append(lines[idx])
        idx += 1

    # 3. Check for old copyright comment block:
    # Look ahead to see if lines starting at idx form an old copyright block
    old_header_detected = False
    temp_idx = idx

    # Skip empty lines
    while temp_idx < len(lines) and lines[temp_idx].strip() == "":
        temp_idx += 1

    if temp_idx < len(lines) and lines[temp_idx].strip().startswith("#"):
        # Check if the comment block contains "Copyright" or "Notty-Bots" or "INNOCENT"
        block_lines = []
        scan_idx = temp_idx
        while scan_idx < len(lines) and (lines[scan_idx].strip().startswith("#") or lines[scan_idx].strip() == ""):
            block_lines.append(lines[scan_idx])
            scan_idx += 1
            # Break if we hit code or non-comment
            if scan_idx < len(lines) and not lines[scan_idx].strip().startswith("#") and lines[scan_idx].strip() != "":
                break

        block_text = "".join(block_lines)
        if (
            ("Copyright" in block_text or "Notty-Bots" in block_text or "INNOCENT FUCKER" in block_text)
            and IDEMPOTENT_HEADER_KEY not in block_text
        ):
            # It's an old header! Strip it
            idx = scan_idx
            # Also strip trailing blank lines right after the old header
            while idx < len(lines) and lines[idx].strip() == "":
                idx += 1
            old_header_detected = True

    prefix = "".join(prefix_lines)
    remaining = "".join(lines[idx:])
    return prefix, remaining


def process_file(filepath: str, dry_run: bool = False):
    syntax = get_syntax_for_file(filepath)
    if not syntax:
        return "skipped", "Unsupported file type"

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
    except UnicodeDecodeError:
        return "skipped", "Binary / Non-UTF-8"
    except Exception as e:
        return "skipped", f"Read error: {e}"

    has_header = IDEMPOTENT_HEADER_KEY in content
    has_footer = IDEMPOTENT_FOOTER_KEY in content

    if has_header and has_footer:
        return "skipped", "Already has header and footer"

    # Select header and footer
    if syntax == "hash":
        header_text = HASH_HEADER
        footer_text = HASH_FOOTER
    elif syntax == "c_style":
        header_text = C_STYLE_HEADER
        footer_text = C_STYLE_FOOTER
    elif syntax == "html":
        header_text = HTML_HEADER
        footer_text = HTML_FOOTER
    else:
        return "skipped", "Unknown syntax"

    prefix, remaining = strip_old_header(content)

    new_content = ""
    # Add prefix (shebang/encoding)
    if prefix:
        new_content += prefix.rstrip("\n") + "\n\n"

    # Add header
    new_content += header_text + "\n\n"

    # Add remaining code
    # Clean leading newlines from remaining
    remaining = remaining.lstrip("\n")
    # Clean old footer if somehow present
    if IDEMPOTENT_FOOTER_KEY in remaining:
        # Strip old footer block
        pass

    # Ensure clean separation before footer
    remaining_clean = remaining.rstrip("\n")
    if remaining_clean:
        new_content += remaining_clean + "\n\n"
    else:
        new_content += "\n"

    # Add footer
    new_content += footer_text + "\n"

    if not dry_run:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)

    return "modified", "Added header & footer"


def main():
    parser = argparse.ArgumentParser(description="Add copyright headers and footers to codebase.")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying files.")
    parser.add_argument("--root", default=".", help="Root directory of the project.")
    args = parser.parse_args()

    root_dir = os.path.abspath(args.root)
    modified = []
    skipped = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        # Exclude directories
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]

        for filename in sorted(filenames):
            filepath = os.path.join(dirpath, filename)
            rel_path = os.path.relpath(filepath, root_dir)

            if filename in SKIP_FILES or filename == "add_headers.py":
                skipped.append((rel_path, "In skip files list"))
                continue

            ext = os.path.splitext(filename)[1].lower()
            if ext in SKIP_EXTENSIONS:
                skipped.append((rel_path, f"Skipped extension ({ext})"))
                continue

            # Process eligible file
            status, reason = process_file(filepath, dry_run=args.dry_run)
            if status == "modified":
                modified.append(rel_path)
            else:
                skipped.append((rel_path, reason))

    print(f"\n========================================================")
    print(f"  ADD HEADERS & FOOTERS SUMMARY (dry_run={args.dry_run})")
    print(f"========================================================")
    print(f"Files Modified: {len(modified)}")
    print(f"Files Skipped:  {len(skipped)}")
    print(f"--------------------------------------------------------\n")

    if modified:
        print("MODIFIED FILES:")
        for f in modified:
            print(f"  [✓] {f}")

    if skipped:
        print("\nSKIPPED FILES:")
        for f, reason in skipped:
            print(f"  [-] {f} ({reason})")


if __name__ == "__main__":
    main()

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================

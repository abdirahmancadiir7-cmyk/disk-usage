#!/usr/bin/env python3
"""
Disk Usage & Large File Finder
---------------------------------
Reports overall disk usage and finds the largest files under a given
directory -- useful for tracking down what's eating up space, or spotting
unexpectedly large files that might indicate a problem (log bloat, a
dumped database, a forgotten download, etc).

Usage:
    python3 disk_usage.py /var/log --top 15
"""

import argparse
import os
import shutil


def human_size(num_bytes):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if num_bytes < 1024:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024
    return f"{num_bytes:.1f} PB"


def find_largest_files(root, top_n):
    files = []
    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            path = os.path.join(dirpath, name)
            try:
                size = os.path.getsize(path)
                files.append((size, path))
            except (FileNotFoundError, PermissionError):
                continue
    files.sort(reverse=True)
    return files[:top_n]


def main():
    parser = argparse.ArgumentParser(description="Show disk usage and find the largest files in a directory.")
    parser.add_argument("path", nargs="?", default="/", help="Directory to scan. Default: /")
    parser.add_argument("--top", type=int, default=10, help="Number of largest files to show. Default: 10.")
    args = parser.parse_args()

    print(f"\n=== Disk Usage: {args.path} ===")
    total, used, free = shutil.disk_usage(args.path)
    print(f"Total: {human_size(total)}   Used: {human_size(used)} ({used/total*100:.0f}%)   Free: {human_size(free)}")

    print(f"\nScanning for the {args.top} largest files under {args.path} (this may take a moment)...\n")
    largest = find_largest_files(args.path, args.top)

    if not largest:
        print("No files found (or none were readable).")
        return

    for size, path in largest:
        print(f"  {human_size(size):>10}   {path}")
    print()


if __name__ == "__main__":
    main()

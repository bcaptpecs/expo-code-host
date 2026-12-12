#!/usr/bin/env python3
"""Print the tap center ("x y") of the first uiautomator node matching a needle.

Usage: find_ui_node.py <window.xml> <needle> [--edittext]

The needle is matched case-insensitively against text, content-desc and class.
With --edittext only text fields are considered, and they win over other nodes.
"""

import re
import sys
import xml.etree.ElementTree as ET

BOUNDS = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")


def main() -> int:
    if len(sys.argv) < 3:
        return 0
    path, needle = sys.argv[1], sys.argv[2].lower()
    edit_only = "--edittext" in sys.argv[3:]

    try:
        root = ET.parse(path).getroot()
    except Exception:
        return 0

    fallback = None
    for node in root.iter("node"):
        cls = node.get("class") or ""
        haystack = " ".join(
            filter(None, [node.get("text"), node.get("content-desc"), cls])
        ).lower()
        is_edit = cls.endswith("EditText")
        if edit_only and not is_edit:
            continue
        if needle not in haystack:
            continue
        match = BOUNDS.match(node.get("bounds") or "")
        if not match:
            continue
        x1, y1, x2, y2 = map(int, match.groups())
        point = f"{(x1 + x2) // 2} {(y1 + y2) // 2}"
        if is_edit:
            print(point)
            return 0
        fallback = fallback or point

    if fallback:
        print(fallback)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

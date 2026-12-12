"""Patch expo-dev-launcher so previews stay in the chat's Android task.

Upstream starts the launcher and the loaded project with
`FLAG_ACTIVITY_NEW_TASK | FLAG_ACTIVITY_CLEAR_TASK`, which throws away the chat
task and makes back exit to the home screen. We keep one task and rely on the
activities being `standard` launch mode (see patch_manifest.py).
"""

import re
from pathlib import Path

p = Path(
    "node_modules/expo-dev-launcher/android/src/debug/java/"
    "expo/modules/devlauncher/DevLauncherController.kt"
)
s = p.read_text()

s = re.sub(
    r"private const val NEW_ACTIVITY_FLAGS = Intent\.FLAG_ACTIVITY_NEW_TASK or\s*"
    r"Intent\.FLAG_ACTIVITY_CLEAR_TASK or\s*"
    r"Intent\.FLAG_ACTIVITY_NO_ANIMATION",
    "private const val NEW_ACTIVITY_FLAGS = Intent.FLAG_ACTIVITY_NEW_TASK or\n"
    "  Intent.FLAG_ACTIVITY_NO_ANIMATION",
    s,
)

s = s.replace(
    "      .apply { addFlags(NEW_ACTIVITY_FLAGS) }",
    "      .apply { addFlags(NEW_ACTIVITY_FLAGS or Intent.FLAG_ACTIVITY_CLEAR_TOP) }",
    1,
)

if "FLAG_ACTIVITY_CLEAR_TASK" in s:
    raise SystemExit("expo-dev-launcher patch did not remove CLEAR_TASK")
if "Intent.FLAG_ACTIVITY_NO_ANIMATION" not in s or "CLEAR_TASK" in s:
    raise SystemExit("expo-dev-launcher patch did not apply")

p.write_text(s)
print("patched expo-dev-launcher:", p)

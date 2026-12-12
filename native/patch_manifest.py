"""Patch the Expo-generated Android manifest for the Expo Code host.

One task, one back stack: the chat is the app entry, and the URL page +
preview are pushed on top of it with standard launch modes. Nothing here may
use NEW_TASK / CLEAR_TASK, otherwise back would leave the chat task.
"""

import re
from pathlib import Path

p = Path("android/app/src/main/AndroidManifest.xml")
s = p.read_text()

# 1. Preview activity: explicit from the chat, never a launcher entry.
preview_activity = """        <activity
            android:name=".PreviewActivity"
            android:exported="false"
            android:label="Expo Code Preview"
            android:launchMode="standard"
            android:theme="@style/AppTheme" />
"""
s = re.sub(
    r"\s*<activity\s+android:name=\"\.PreviewActivity\".*?</activity>",
    "",
    s,
    flags=re.S,
)
s = s.replace("</application>", preview_activity + "    </application>")

# 2. Host React activity: standard launch mode (same task), no task affinity.
m = re.search(r'<activity[^>]*android:name="\.MainActivity"[^>]*>', s)
if not m:
    raise SystemExit("MainActivity not found")
tag = m.group(0)
tag = re.sub(r'\s+android:taskAffinity="[^"]*"', "", tag)
if "android:launchMode=" in tag:
    tag = re.sub(r'android:launchMode="[^"]*"', 'android:launchMode="standard"', tag)
else:
    tag = tag.replace("<activity ", '<activity android:launchMode="standard" ', 1)
s = s[: m.start()] + tag + s[m.end() :]

# 3. The dev launcher is a page of the chat task, not a separate singleTask.
s = re.sub(
    r'\s*<activity\s+android:name="expo\.modules\.devlauncher\.launcher\.DevLauncherActivity".*?</activity>',
    "",
    s,
    flags=re.S,
)
s = s.replace(
    "</application>",
    """        <activity
            android:name="expo.modules.devlauncher.launcher.DevLauncherActivity"
            android:launchMode="singleTop"
            tools:node="merge"
            tools:replace="android:launchMode" />
    </application>""",
)


# 4. Remove the launcher filter from the Expo React activity so the app icon
#    opens the chat. The dev launcher is pointed at this activity at runtime.
def strip_launcher_filter(manifest: str, activity_name: str) -> str:
    pattern = re.compile(
        rf'(<activity[^>]*android:name="{re.escape(activity_name)}"[^>]*>)(.*?)(</activity>)',
        re.S,
    )

    def replace(match: re.Match) -> str:
        body = match.group(2)
        body = re.sub(
            r"\s*<intent-filter>\s*<action android:name=\"android\.intent\.action\.MAIN\"\s*/>"
            r"\s*<category android:name=\"android\.intent\.category\.LAUNCHER\"\s*/>\s*</intent-filter>",
            "",
            body,
        )
        return match.group(1) + body + match.group(3)

    return pattern.sub(replace, manifest)


s = strip_launcher_filter(s, ".MainActivity")

p.write_text(s)
print("PreviewActivity present:", "PreviewActivity" in p.read_text())
print("one task: no taskAffinity:", "taskAffinity" not in p.read_text())
print("dev launcher standard:", 'launchMode="standard"' in p.read_text())

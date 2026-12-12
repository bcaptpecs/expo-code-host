"""Patch the Expo-generated Android manifest for the Expo Code host.

The generated project has two MAIN/LAUNCHER activities (the Expo React activity and,
via the opencode AAR, the chat activity), and the preview activity we add would be a
third. That makes the app icon ambiguous and lets expo-dev-launcher's CLEAR_TASK
destroy the chat task. This patch keeps a single app entry (the chat) and moves all
preview activities into their own task.
"""

import re
from pathlib import Path

PREVIEW_AFFINITY = "com.expocode.host.preview"

p = Path("android/app/src/main/AndroidManifest.xml")
s = p.read_text()

# 1. The preview activity is launched explicitly from the chat, never from the
#    launcher. Keeping it out of the launcher list leaves one app entry.
preview_activity = f"""        <activity
            android:name=".PreviewActivity"
            android:exported="false"
            android:label="Expo Code Preview"
            android:theme="@style/AppTheme" />
"""
if "PreviewActivity" in s:
    # Drop any previously added launcher block.
    s = re.sub(
        r"\s*<activity\s+android:name=\"\.PreviewActivity\".*?</activity>",
        "",
        s,
        flags=re.S,
    )
s = s.replace("</application>", preview_activity + "    </application>")

# 2. The Expo React activity hosts loaded Metro projects. Give it (and the dev
#    launcher) their own task affinity so `FLAG_ACTIVITY_CLEAR_TASK` cannot wipe the
#    task that contains the chat.
if "com.expocode.host.preview" not in s:
    s = s.replace(
        'android:name=".MainActivity"',
        f'android:name=".MainActivity" android:taskAffinity="{PREVIEW_AFFINITY}"',
        1,
    )
    s = s.replace(
        "</application>",
        f"""        <activity
            android:name="expo.modules.devlauncher.launcher.DevLauncherActivity"
            android:taskAffinity="{PREVIEW_AFFINITY}"
            tools:node="merge" />
    </application>""",
    )

# 3. Remove the launcher filter from the Expo React activity so the app icon opens
#    the chat. The dev launcher is pointed at this activity explicitly at runtime.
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
print("MainActivity taskAffinity:", PREVIEW_AFFINITY in p.read_text())

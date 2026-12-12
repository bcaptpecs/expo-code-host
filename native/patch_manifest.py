from pathlib import Path

p = Path("android/app/src/main/AndroidManifest.xml")
s = p.read_text()
activity = """        <activity
            android:name=".PreviewActivity"
            android:exported="true"
            android:label="Expo Code Preview"
            android:theme="@style/AppTheme">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
"""
if "PreviewActivity" not in s:
    s = s.replace("</application>", activity + "    </application>")
    p.write_text(s)
print("PreviewActivity present:", "PreviewActivity" in p.read_text())

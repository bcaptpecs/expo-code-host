"""Point expo-dev-launcher at the Expo React activity used for previews.

The dev launcher normally resolves the host's launcher activity, which is the chat
activity here. The chat is not a ReactActivity, so the loaded Metro project could not
render. Setting its launcher class explicitly (debug only, via reflection so release
builds still compile) makes it start `com.expocode.host.MainActivity` instead.
"""

from pathlib import Path

p = Path("android/app/src/main/java/com/expocode/host/MainApplication.kt")
s = p.read_text()

marker = "ApplicationLifecycleDispatcher.onApplicationCreate(this)"
snippet = """
    // expo-dev-launcher is a debug-only dependency; reflection keeps release builds
    // compiling. It must launch the React activity, not the chat activity.
    runCatching {
      val controller = Class.forName("expo.modules.devlauncher.DevLauncherController")
      controller
        .getMethod(
          "initialize",
          android.content.Context::class.java,
          ReactHost::class.java,
          Class::class.java,
        )
        .invoke(null, this, reactHost, Class.forName("com.expocode.host.MainActivity"))
    }
"""

if "DevLauncherController" not in s:
    if marker not in s:
        raise SystemExit("MainApplication.onCreate marker not found")
    s = s.replace(marker, marker + snippet, 1)
    p.write_text(s)

print("dev launcher wired:", "DevLauncherController" in p.read_text())

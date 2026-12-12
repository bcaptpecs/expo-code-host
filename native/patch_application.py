"""Point expo-dev-launcher at the Expo React activity used for previews.

The dev launcher resolves the host's launcher activity, which is now the chat
activity. The chat is not a ReactActivity, so the loaded Metro project could not
render. We set the dev launcher's launcher class field directly instead of calling
`initialize` again (a second call replaces the controller singleton and breaks the
in-flight load). Reflection keeps release builds compiling; they simply skip it.
"""

from pathlib import Path

p = Path("android/app/src/main/java/com/expocode/host/MainApplication.kt")
s = p.read_text()

marker = "ApplicationLifecycleDispatcher.onApplicationCreate(this)"
snippet = """
    // expo-dev-launcher is a debug-only dependency; reflection keeps release builds
    // compiling. Point it at the React activity instead of the chat activity.
    runCatching {
      val controller = Class.forName("expo.modules.devlauncher.DevLauncherController")
      val target = Class.forName("com.expocode.host.MainActivity")
      val field = runCatching { controller.getDeclaredField("sLauncherClass") }
        .getOrElse {
          Class.forName("expo.modules.devlauncher.DevLauncherController\\$Companion")
            .getDeclaredField("sLauncherClass")
        }
      field.isAccessible = true
      field.set(null, target)
    }.onFailure {
      android.util.Log.w("ExpoCode", "Could not point dev launcher at the preview activity", it)
    }
"""

if "sLauncherClass" not in s:
    if marker not in s:
        raise SystemExit("MainApplication.onCreate marker not found")
    s = s.replace(marker, marker + snippet, 1)
    p.write_text(s)

print("dev launcher wired:", "sLauncherClass" in p.read_text())

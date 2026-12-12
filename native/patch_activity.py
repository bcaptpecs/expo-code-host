"""Zero the preview activity's window transitions.

The launch intents already carry FLAG_ACTIVITY_NO_ANIMATION, but finishing the
preview would still play the theme's close animation. Matching expo-dev-launcher's
behaviour keeps the chat -> URL -> preview transitions invisible.
"""

from pathlib import Path

p = Path("android/app/src/main/java/com/expocode/host/MainActivity.kt")
s = p.read_text()

if "overridePendingTransition" not in s:
    anchor = "    super.onCreate(null)\n"
    if anchor not in s:
        raise SystemExit("MainActivity onCreate anchor not found")
    s = s.replace(
        anchor,
        anchor
        + """    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
      overrideActivityTransition(OVERRIDE_TRANSITION_OPEN, 0, 0)
      overrideActivityTransition(OVERRIDE_TRANSITION_CLOSE, 0, 0)
    }
""",
        1,
    )

    marker = "  /**\n   * Returns the name of the main component registered from JavaScript."
    if marker not in s:
        raise SystemExit("MainActivity component-name anchor not found")
    s = s.replace(
        marker,
        """  override fun onPause() {
    super.onPause()
    @Suppress("DEPRECATION")
    overridePendingTransition(0, 0)
  }

"""
        + marker,
        1,
    )
    p.write_text(s)

print("zero transitions:", "overridePendingTransition" in p.read_text())

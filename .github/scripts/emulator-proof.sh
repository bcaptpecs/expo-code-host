#!/usr/bin/env bash
# Drives the emulator proof for the Expo Code host.
#
# `reactivecircus/android-emulator-runner` runs every line of its `script` input in a
# separate `sh -c`, so nothing (functions, variables) can span lines. Keeping the whole
# flow in this file makes it a single command for the action.
set -u

cd "$GITHUB_WORKSPACE"
mkdir -p out

dump_ui() {
  adb shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1 || true
  adb pull /sdcard/ui.xml /tmp/ui.xml >/dev/null 2>&1 || true
}

tap_node() {
  local needle="$1"
  local extra="${2:-}"
  local xy
  # shellcheck disable=SC2086
  xy=$(python3 .github/scripts/find_ui_node.py /tmp/ui.xml "$needle" $extra)
  if [ -n "$xy" ]; then
    # shellcheck disable=SC2086
    adb shell input tap $xy
    return 0
  fi
  return 1
}

dump_tasks() {
  adb shell dumpsys activity activities | grep -E "Task\\{|Hist #" | head -30
}

sleep 30
adb shell input tap 540 1290 || true
adb shell input keyevent 4 || true

echo "--- start Metro ---"
if ! curl -sf http://localhost:8081/status >/dev/null 2>&1; then
  CI=1 npx expo start --port 8081 > /tmp/metro.log 2>&1 &
fi
for _ in $(seq 1 90); do
  if curl -sf http://localhost:8081/status >/dev/null 2>&1; then
    break
  fi
  sleep 2
done
curl -s http://localhost:8081/status || true
echo

echo "--- install ---"
adb install -r out/ExpoCodeHost.apk

echo "--- app entry activity ---"
adb shell cmd package resolve-activity --brief com.expocode.host | tail -1

# Start the way a user does: from the chat activity.
echo "--- open chat ---"
adb shell am start -n com.expocode.host/ai.opencode.app.MainActivity
sleep 8
dump_ui
tap_node "Allow" >/dev/null || true
tap_node "Continue" >/dev/null || true
sleep 2
adb exec-out screencap -p > out/host-chat.png
echo "--- tasks after chat ---"
dump_tasks

echo "--- open the embedded dev launcher ---"
adb shell am start -n com.expocode.host/expo.modules.devlauncher.launcher.DevLauncherActivity
sleep 10

dump_ui
adb exec-out screencap -p > out/host-launcher.png

# Dismiss onboarding or permission dialogs if the launcher shows them.
for _ in 1 2 3 4; do
  tap_node "Continue" || tap_node "Next" || tap_node "Allow" || tap_node "Get started" || break
  sleep 2
  dump_ui
done

# Type the Metro URL into the launcher and connect to it.
if tap_node "http" --edittext || tap_node "http"; then
  sleep 1
  adb shell input text 'http://10.0.2.2:8081'
  sleep 1
  adb shell input keyevent 66
fi
sleep 50

# If Enter did not trigger the load, tap Connect explicitly.
dump_ui
tap_node "Connect" || true
sleep 10

# After the bundle loads, the dev menu shows its first-run onboarding sheet.
dump_ui
for _ in 1 2 3; do
  tap_node "Continue" || tap_node "Close" || tap_node "Done" || break
  sleep 1
  dump_ui
done

adb exec-out screencap -p > out/host-screenshot.png
echo "--- tasks after load ---"
dump_tasks

# Exercise the back stack: preview, URL page and chat share one task, so back
# must step preview -> URL page -> chat instead of falling through to home.
adb shell input keyevent 4
sleep 3
echo "--- after back 1 ---"
dump_tasks
adb exec-out screencap -p > out/host-back1.png

adb shell input keyevent 4
sleep 3
echo "--- after back 2 ---"
dump_tasks
adb exec-out screencap -p > out/host-back2.png

focus=$(adb shell dumpsys window | grep -iE 'mCurrentFocus|mFocusedApp' | head -2)
echo "focus: $focus"

adb logcat -d -v time > out/logcat.txt
echo "--- app pid ---"
adb shell pidof com.expocode.host || true
exit 0

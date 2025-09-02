#!/usr/bin/env bash
set -euo pipefail

APP_NAME="AutoClicker"                               # 볼륨/DMG 이름
APP_BUNDLE="dist/AutoClicker.app"                    # PyInstaller 결과물
ICON_FILE="/Users/luluroh/autoclick_app/lulu.icns"   # 볼륨 아이콘 .icns (없으면 빈 값)
BG_PNG=""                                            # 배경 PNG (선택: 없으면 빈 값)

RW_DMG="${APP_NAME}-rw.dmg"
FINAL_DMG="${APP_NAME}.dmg"
STAGE="dmg_root"
MNT="/Volumes/${APP_NAME}"

# 0) 체크
[[ -d "$APP_BUNDLE" ]] || { echo "❌ $APP_BUNDLE 없음. 먼저 PyInstaller로 .app 빌드하세요."; exit 1; }
command -v SetFile >/dev/null 2>&1 || echo "ℹ️ SetFile 없음: Xcode CLT 필요하면 'xcode-select --install'"

# 1) 정리
rm -rf "$STAGE" "$RW_DMG" "$FINAL_DMG"

# 2) 스테이징
mkdir -p "$STAGE"
cp -R "$APP_BUNDLE" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
if [[ -n "$BG_PNG" && -f "$BG_PNG" ]]; then
  mkdir -p "$STAGE/.background"
  cp "$BG_PNG" "$STAGE/.background/background.png"
fi

# 3) R/W DMG
hdiutil create -volname "$APP_NAME" -srcfolder "$STAGE" -ov -fs HFS+ -format UDRW "$RW_DMG"

# 4) 마운트
hdiutil attach "$RW_DMG" -mountpoint "$MNT"

# 5) 볼륨 아이콘 (선택)
if [[ -n "$ICON_FILE" && -f "$ICON_FILE" ]]; then
  cp "$ICON_FILE" "$MNT/.VolumeIcon.icns" || true
  SetFile -a C "$MNT" || true
fi

# 6) Finder 레이아웃 (아이콘 위치/배경/창크기)
osascript <<EOF
tell application "Finder"
  tell disk "${APP_NAME}"
    open
    set current view of container window to icon view
    set toolbar visible of container window to false
    set statusbar visible of container window to false
    delay 0.15
    set the bounds of container window to {200, 120, 800, 520}
    set viewOptions to the icon view options of container window
    set arrangement of viewOptions to not arranged
    set icon size of viewOptions to 100
    try
      set background picture of viewOptions to file ".background:background.png"
    end try
    set appFile to file "${APP_NAME}.app"
    set appLink to file "Applications"
    set position of appFile to {175, 120}
    set position of appLink to {425, 120}
    delay 0.2
    close
    open
    update without registering applications
    delay 0.2
    close
  end tell
end tell
EOF

# 7) 언마운트 (열려 있으면 강제)
(hdiutil detach "$MNT") || (sleep 1; hdiutil detach -force "$MNT")

# 8) 읽기전용 압축 변환
hdiutil convert "$RW_DMG" -format UDZO -o "$FINAL_DMG"

# 9) 정리
rm -rf "$STAGE" "$RW_DMG"

echo "✅ Done: $(pwd)/$FINAL_DMG"

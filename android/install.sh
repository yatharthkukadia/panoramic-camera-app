#!/bin/bash
# Quick installer script for Android

echo "Panoramic Camera - Quick Installer"
echo ""

# Check if device is connected
if ! adb devices | grep -q "device$"; then
    echo "❌ No Android device found!"
    echo ""
    echo "Steps to connect:"
    echo "1. Enable USB Debugging on phone:"
    echo "   Settings → About Phone → Build Number (tap 7 times)"
    echo "   Settings → Developer Options → USB Debugging (toggle ON)"
    echo ""
    echo "2. Connect phone via USB cable"
    echo "3. Run this script again"
    exit 1
fi

echo "✅ Device detected!"
echo ""

if [ -f "bin/panoramic-full-1.0.0.apk" ]; then
    echo "📱 Installing Panoramic Camera Full Version..."
    adb install -r bin/panoramic-full-1.0.0.apk
    echo ""
    echo "✅ Installation complete!"
    echo "App should now appear in your app drawer."
elif [ -f "bin/panoramic-lite-1.0.0.apk" ]; then
    echo "📱 Installing Panoramic Camera Lite Version..."
    adb install -r bin/panoramic-lite-1.0.0.apk
    echo ""
    echo "✅ Installation complete!"
else
    echo "❌ APK file not found!"
    echo "Run: bash build_apk.sh"
    echo "Then run this installer again."
    exit 1
fi

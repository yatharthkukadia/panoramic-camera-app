#!/bin/bash

# Build script for creating APK files
# This script automates the APK building process

set -e

echo "========================================"
echo "Panoramic Camera APK Builder"
echo "========================================"
echo ""

# Check if buildozer is installed
if ! command -v buildozer &> /dev/null; then
    echo "❌ buildozer not found. Installing..."
    pip install buildozer cython
fi

cd android

echo "📦 Building Full Version APK..."
cp main.py main_temp.py
buildozer android debug
mv bin/Panoramic-*-debug.apk bin/panoramic-full-1.0.0.apk
echo "✅ Full version built: bin/panoramic-full-1.0.0.apk"
echo ""

echo "📦 Building Lite Version APK..."
cp simple_version.py main.py
buildozer android debug
mv bin/Panoramic-*-debug.apk bin/panoramic-lite-1.0.0.apk
echo "✅ Lite version built: bin/panoramic-lite-1.0.0.apk"
echo ""

# Restore original
mv main_temp.py main.py

echo "========================================"
echo "✅ Build Complete!"
echo "========================================"
echo ""
echo "APK Files Created:"
ls -lh bin/panoramic-*.apk
echo ""
echo "Installation command:"
echo "adb install -r bin/panoramic-full-1.0.0.apk"
echo ""

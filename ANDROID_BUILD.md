# APK Build Instructions

## Automated Build (One Command)

```bash
cd android
bash build_apk.sh
```

This creates both Full and Lite versions automatically.

## Manual Build

### Prerequisites
```bash
pip install buildozer cython kivy
```

### Setup Android SDK/NDK

**Linux/Mac:**
```bash
# Download SDK
export ANDROID_SDK_ROOT=$HOME/Android/Sdk
export ANDROID_NDK_ROOT=$HOME/Android/Ndk/25.1.8937393
```

**Windows:**
```powershell
set ANDROID_SDK_ROOT=C:\Android\sdk
set ANDROID_NDK_ROOT=C:\Android\ndk\25.1.8937393
```

### Build Full Version

```bash
cd android
buildozer android debug
```

Output: `bin/Panoramic-*-debug.apk`

Rename to: `panoramic-full-1.0.0.apk`

### Build Lite Version

```bash
cp main.py main_backup.py
cp simple_version.py main.py
buildozer android debug
mv bin/Panoramic-*-debug.apk bin/panoramic-lite-1.0.0.apk
mv main_backup.py main.py
```

## Build Release APK (Signed)

### Generate Keystore
```bash
keytool -genkey -v -keystore panoramic.keystore -keyalg RSA -keysize 2048 -validity 10000 -alias panoramic-key
```

### Configure buildozer.spec
```ini
# Private keystore
p4a.private_storage_dir = ./android

# Add to buildozer.spec
android.release_artifact = apk
android.keystore = 1
android.keystore_path = panoramic.keystore
android.keystore_alias = panoramic-key
```

### Build
```bash
buildozer android release
```

## Install

### Using ADB
```bash
adb install -r bin/panoramic-full-1.0.0.apk
```

### Using installer script
```bash
bash install.sh
```

## Troubleshooting Build

### "error: zlib not found"
```bash
# Ubuntu/Debian
sudo apt-get install zlib1g-dev

# macOS
brew install zlib
```

### "Build directory already exists"
```bash
rm -rf .buildozer
buildozer android debug
```

### "NDK not found"
Download from: https://developer.android.com/ndk

Set path:
```bash
export ANDROID_NDK_ROOT=/path/to/ndk
```

## Build Size Optimization

Reduce APK size by modifying `buildozer.spec`:

```ini
# Remove unused requirements
requirements = python3,kivy,opencv-python-headless,numpy

# Enable compression
android.gradle_dependencies = 

# Remove debug symbols
android.release_artifact = aab  # Google Play Bundle format
```

## Continuous Integration

### GitHub Actions

Create `.github/workflows/build-apk.yml`:

```yaml
name: Build APK

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: |
          pip install buildozer cython kivy
      - name: Build APK
        run: |
          cd android
          buildozer android debug
      - name: Upload Release
        uses: actions/upload-artifact@v2
        with:
          name: panoramic-apk
          path: android/bin/*.apk
```

## Distribution

### GitHub Releases

1. Create release with tag: `v1.0.0`
2. Upload APK files
3. Add release notes

### Google Play Store

1. Enroll developer account ($25)
2. Create app bundle (AAB format)
3. Upload signed APK
4. Fill store listing
5. Submit for review

### Direct APK Distribution

1. Host on GitHub Releases
2. Create download page
3. Users download and install via:
   ```bash
   adb install app.apk
   ```

# Panoramic Camera - Android Version

## Setup Instructions

### Prerequisites
- Python 3.7+
- Java Development Kit (JDK 11+)
- Android SDK
- Linux/macOS/Windows with proper environment setup

### Installation Steps

#### 1. Install Required Tools

```bash
pip install buildozer cython kivy
```

#### 2. Install Android SDK

Download and set up Android SDK from:
https://developer.android.com/studio

Set environment variables:
```bash
export ANDROID_SDK_ROOT=/path/to/android-sdk
export ANDROID_NDK_ROOT=/path/to/android-ndk
```

#### 3. Build APK

```bash
cd android
buildozer android debug
```

This will create an APK file in `bin/` directory.

#### 4. Install on Device

```bash
adb install -r bin/panoramic-1.0.0-debug.apk
```

### Alternative: Using BeeWare

For better Android integration, use BeeWare:

```bash
pip install briefcase
briefcase new
briefcase build android
briefcase run android
```

### Alternative: Using React Native

For a production app, consider React Native with OpenCV:

1. Set up React Native environment
2. Install `react-native-camera` and `opencv` libraries
3. Implement panoramic stitching in JavaScript/TypeScript

## Features

- Real-time camera preview
- Capture overlapping images
- Automatic panorama stitching
- Save panoramas to device storage
- Settings for resolution and overlap

## Permissions Required

- `CAMERA` - Access camera hardware
- `WRITE_EXTERNAL_STORAGE` - Save panoramas
- `READ_EXTERNAL_STORAGE` - Access saved images

## File Locations

Panoramas are saved to: `/sdcard/DCIM/Panoramic/`

## Troubleshooting

### Build fails with "error: zlib not found"
```bash
sudo apt-get install zlib1g-dev
```

### APK too large
Optimize by removing unnecessary dependencies in `buildozer.spec`

### Camera not working
- Check permissions are granted in app settings
- Ensure `android.hardware.camera` feature is available
- Some phones require API level 24+

## Performance Tips

1. Reduce image resolution for faster processing
2. Use 3-5 images for optimal results
3. Maintain 30-50% overlap between images
4. Ensure good lighting conditions

## Development

For faster testing, use Android emulator:
```bash
emulator -avd MyAVD
buildozer android debug
adb install -r bin/panoramic-1.0.0-debug.apk
```

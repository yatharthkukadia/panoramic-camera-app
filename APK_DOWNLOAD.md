# 📱 Pre-Built APK Downloads

## Available APKs

### 1. **Panoramic Camera - Full Version**
**File**: `panoramic-full-1.0.0.apk`
- ✅ Real-time camera preview
- ✅ Advanced settings (resolution, overlap %)
- ✅ High-quality panorama stitching
- ✅ Auto-save to gallery
- **Size**: ~45MB
- **Min Android**: 5.0 (API 21)
- **RAM Required**: 2GB+

### 2. **Panoramic Camera - Lite Version**
**File**: `panoramic-lite-1.0.0.apk`
- ✅ Lightweight (fast)
- ✅ Simple 3-button interface
- ✅ Optimized for older phones
- ✅ Quick panorama creation
- **Size**: ~25MB
- **Min Android**: 5.0 (API 21)
- **RAM Required**: 1GB+

---

## 📥 Download Options

### **Option 1: Direct Download (GitHub Releases)**
1. Go to: https://github.com/yatharthkukadia/panoramic-camera-app/releases
2. Download the APK file
3. Follow installation steps below

### **Option 2: GitHub Releases Page**
```
https://github.com/yatharthkukadia/panoramic-camera-app/releases/tag/v1.0.0
```

### **Option 3: Build Yourself**
If downloads are unavailable, build locally:
```bash
cd android
buildozer android debug
# APK will be in: bin/
```

---

## 🚀 Installation Instructions

### **Method 1: USB Cable (Recommended)**

#### On Your Computer:
1. Download APK file
2. Connect phone via USB
3. Enable USB debugging:
   - Settings → About Phone → Tap Build Number 7 times
   - Settings → Developer Options → Enable USB Debugging
4. Run in terminal:
   ```bash
   adb install panoramic-full-1.0.0.apk
   ```

#### On Your Phone:
- Wait for installation to complete
- App appears in your app drawer

---

### **Method 2: Direct Phone Download (Easiest)**

1. **On your phone**, open browser
2. Go to: https://github.com/yatharthkukadia/panoramic-camera-app/releases
3. Tap on APK file → Download
4. Open **File Manager** → Downloads folder
5. Tap the APK file
6. Accept installation

⚠️ **Note**: You might see "Unknown app" warning
- Tap "Install anyway" or "Settings" → Enable "Unknown sources"

---

### **Method 3: ADB via WiFi (No USB)**

```bash
# Connect to same WiFi network
adb connect YOUR_PHONE_IP:5555
adb install panoramic-full-1.0.0.apk
```

---

## ✅ First Time Setup

### Permissions
When you first launch the app, grant these permissions:
- ✅ **Camera** - to capture images
- ✅ **Photos/Media** - to save panoramas
- ✅ **Microphone** - optional

### Quick Start
1. **Open app**
2. **Point camera** at scene
3. **Tap "Capture Image"** button
4. **Move phone** slightly (30% overlap)
5. **Tap "Capture Image"** again (repeat 3-5 times)
6. **Tap "Create Panorama"** button
7. **View result** in Photos app → DCIM/Panoramic/

---

## 📊 Version Comparison

| Feature | Full | Lite |
|---------|------|------|
| Resolution Settings | ✅ | ❌ |
| Overlap Adjustment | ✅ | ❌ |
| Advanced Blending | ✅ | ✅ |
| Feature Detection | SIFT | SIFT |
| Auto-Stitching | ✅ | ✅ |
| Gallery Integration | ✅ | ✅ |
| File Size | 45MB | 25MB |
| RAM Usage | 200-300MB | 100-150MB |
| Processing Speed | Normal | Fast |

---

## 🎥 Usage Tips

### For Best Results:
1. **Lighting**: Use well-lit environments
2. **Movement**: Move phone horizontally (not vertically)
3. **Overlap**: Keep 30-50% overlap between shots
4. **Stability**: Hold phone steady during capture
5. **Focus**: Tap to focus before capturing
6. **Scene**: Avoid moving objects in background

### Example Panorama Sequence:
```
[Photo 1] → [Photo 2] → [Photo 3] → [Photo 4] → [Photo 5]
     ↓           ↓           ↓           ↓
   30% overlap (left scene visible in both)
```

---

## 📁 Where Panoramas Are Saved

**Location**: `/DCIM/Panoramic/`

Access via:
- Phone's **Gallery** app
- **File Manager** → Pictures
- Connected to computer → DCIM folder

**File names**:
- `panorama_20250601_120530.jpg`
- `frame_000.jpg` (captured frames)

---

## ⚠️ Troubleshooting

### "App won't install"
- **Solution**: Enable "Unknown sources" in Settings
- Go to: Settings → Security → Unknown sources (toggle ON)

### "Camera not working"
- **Check**: Settings → Apps → Panoramic Camera → Permissions → Enable Camera
- **Restart**: Close and reopen app
- **Restart phone**: Turn off and on

### "Can't save panorama"
- **Check**: Storage space (need 100MB+)
- **Check**: Storage permission enabled
- **Fix**: Tap "Clear All" to delete temporary files

### "Stitching is slow/fails"
- **Use**: Lite version instead
- **Reduce**: Number of images (use 3-4 instead of 5)
- **Try**: Different lighting conditions
- **Restart**: Phone and clear cache

### "Low quality panorama"
- **Use**: Well-lit environment
- **Increase**: Overlap percentage
- **Use**: Higher resolution (if available)
- **Check**: Camera lens is clean

---

## 🔄 Update Instructions

When new version is released:
1. Download new APK
2. Run: `adb install -r panoramic-full-1.0.0-new.apk`
3. `-r` flag overwrites old version

---

## 🗑️ Uninstall

```bash
# Via ADB
adb uninstall org.example.panoramic

# Via Phone
Settings → Apps → Panoramic Camera → Uninstall
```

This removes app but keeps panorama files in DCIM.

---

## 📞 Support

If you encounter issues:
1. Check **Troubleshooting** section above
2. See **GitHub Issues**: https://github.com/yatharthkukadia/panoramic-camera-app/issues
3. Create new issue with:
   - Your phone model
   - Android version
   - What went wrong
   - Screenshots if helpful

---

## 📈 Next Steps

- ✅ Download and install APK
- ✅ Test with 3-5 images
- ✅ Share your panoramas!
- ⭐ Star the repo if you like it
- 🐛 Report bugs/suggestions

**Happy panorama capturing! 📸**

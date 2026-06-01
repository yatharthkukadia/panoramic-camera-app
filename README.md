# Equirectangular Panoramic Camera App

A Python application that captures overlapping images and stitches them together into an equirectangular panoramic image.

## Features

- Captures overlapping images from a camera or webcam
- Automatic feature detection and matching
- Image stitching with seamless blending
- Equirectangular projection support
- Real-time preview
- Batch processing capability
- **Android support with Kivy framework**

## Installation

### Requirements

- Python 3.8+
- OpenCV (cv2)
- NumPy
- Pillow
- scikit-image
- scikit-learn

### Setup

```bash
git clone https://github.com/yatharthkukadia/panoramic-camera-app.git
cd panoramic-camera-app
pip install -r requirements.txt
```

## Usage

### Desktop: Capture Images from Webcam

```python
from panoramic_app import PanoramicCamera

# Initialize the camera
camera = PanoramicCamera()

# Capture overlapping images (interactive mode)
camera.capture_images_interactive(num_images=5, overlap_percentage=30)

# Create panorama
panorama = camera.create_panorama()
panorama.save('panorama.jpg')
```

### Desktop: Process Existing Images

```python
from panoramic_app import PanoramicStitcher

# Process images from a directory
stitcher = PanoramicStitcher('images_folder')
panorama = stitcher.stitch_images()
panorama.save('output_panorama.jpg')
```

### Android: Download and Install

1. Go to [Releases](https://github.com/yatharthkukadia/panoramic-camera-app/releases)
2. Download `panoramic-full-1.0.0.apk` or `panoramic-lite-1.0.0.apk`
3. Install on your Android phone
4. Grant camera and storage permissions
5. Start capturing!

See [APK_DOWNLOAD.md](APK_DOWNLOAD.md) for detailed instructions.

### Desktop: Equirectangular Projection

```python
from panoramic_app import EquirectangularProjector

# Convert panorama to equirectangular format
projector = EquirectangularProjector()
equirect_image = projector.project(panorama_image)
equirect_image.save('equirectangular_panorama.jpg')
```

### Command Line Interface

```bash
# Capture images interactively
python -m panoramic_app capture --num-images 5 --overlap 30

# Stitch existing images
python -m panoramic_app stitch --input images_folder --output panorama.jpg

# Create equirectangular projection
python -m panoramic_app project --input panorama.jpg --output equirect.jpg --width 4096 --height 2048
```

## How It Works

1. **Image Capture**: Captures overlapping images (typically 30-50% overlap)
2. **Feature Detection**: Uses SIFT/AKAZE to detect keypoints and descriptors
3. **Feature Matching**: Matches features between consecutive images
4. **Homography Estimation**: Calculates transformation matrices using RANSAC
5. **Image Blending**: Seamlessly blends overlapping regions using multi-band blending
6. **Equirectangular Projection**: Projects the stitched panorama to equirectangular format

## Android App Features

### Full Version (`panoramic-full-1.0.0.apk`)
- Real-time camera preview
- Advanced settings (resolution, overlap %)
- High-quality panorama stitching
- Auto-save to gallery
- **Size**: ~45MB
- **Min Android**: 5.0

### Lite Version (`panoramic-lite-1.0.0.apk`)
- Lightweight and fast
- Simple 3-button interface
- Optimized for older phones
- **Size**: ~25MB
- **Min Android**: 5.0

## Parameters

- `overlap_percentage`: Recommended 30-50% for stable stitching
- `num_images`: More images = larger panorama but longer processing
- `blend_width`: Width of blending region (default: 50 pixels)
- `equirect_width`: Output equirectangular width (default: 4096)
- `equirect_height`: Output equirectangular height (default: 2048)

## Examples

See the `examples/` directory for complete examples.

## Performance Tips

- Use images with good lighting conditions
- Maintain consistent camera height and rotation center
- Avoid sudden changes in exposure between frames
- Use higher resolution images for better panorama quality
- For Android, use Lite version on older phones

## Troubleshooting

### Desktop
- **Poor stitching**: Ensure sufficient overlap between images
- **Blurry output**: Check camera focus and lighting
- **Memory issues**: Process fewer images at once or use lower resolution

### Android
See [APK_DOWNLOAD.md](APK_DOWNLOAD.md#-troubleshooting) for mobile troubleshooting.

## File Structure

```
panoramic-camera-app/
├── panoramic_app/          # Main Python package
│   ├── __init__.py
│   ├── camera.py          # Camera capture module
│   ├── stitcher.py        # Image stitching module
│   ├── projector.py       # Equirectangular projection
│   ├── utils.py           # Utility functions
│   └── __main__.py        # CLI entry point
├── android/               # Android app (Kivy)
│   ├── main.py            # Full version
│   ├── simple_version.py  # Lite version
│   ├── buildozer.spec     # Build configuration
│   ├── build_apk.sh       # Build script
│   └── install.sh         # Installation script
├── examples/              # Example scripts
│   ├── capture_and_stitch.py
│   ├── stitch_from_directory.py
│   └── continuous_capture.py
├── requirements.txt       # Python dependencies
├── setup.py              # Package setup
├── README.md             # This file
├── APK_DOWNLOAD.md       # APK installation guide
└── ANDROID_BUILD.md      # Android build guide
```

## License

MIT License

## Author

Yatharth Kukadia

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. See GitHub Issues: https://github.com/yatharthkukadia/panoramic-camera-app/issues
3. Create new issue with details about your environment and the problem

"""Example: Continuous image capture"""

from panoramic_app import PanoramicCamera


def main():
    """Capture images continuously at regular intervals."""
    # Initialize camera
    camera = PanoramicCamera(camera_id=0)

    # Capture images continuously
    print("Continuous Image Capture")
    print("="*40)
    images = camera.capture_images_continuous(
        num_images=5,
        delay_ms=1000  # 1 second between captures
    )

    print(f"\nCaptured {len(images)} images")

    # Preview captured images
    camera.preview_images()


if __name__ == '__main__':
    main()

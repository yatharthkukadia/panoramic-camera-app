"""Example: Capture images and create panorama"""

from panoramic_app import PanoramicCamera


def main():
    """Capture images interactively and create panorama."""
    # Initialize camera
    camera = PanoramicCamera(camera_id=0)

    # Capture images interactively
    print("Interactive Image Capture")
    print("="*40)
    images = camera.capture_images_interactive(
        num_images=5,
        overlap_percentage=30
    )

    if len(images) >= 2:
        # Create and save panorama
        print("\nCreating panorama...")
        panorama = camera.create_panorama(
            equirectangular=False,
            output_path='output/panorama.jpg'
        )

        if panorama:
            print(f"✓ Panorama created: {panorama.width}x{panorama.height}")
    else:
        print("Not enough images to create panorama")


if __name__ == '__main__':
    main()

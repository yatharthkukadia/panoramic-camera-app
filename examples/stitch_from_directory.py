"""Example: Stitch images from a directory"""

from panoramic_app import PanoramicStitcher, EquirectangularProjector


def main():
    """Stitch images from directory and apply projections."""
    # Load and stitch images
    print("Image Stitching from Directory")
    print("="*40)

    stitcher = PanoramicStitcher('path/to/images')
    panorama = stitcher.stitch_images(
        detector='sift',
        output_path='output/panorama.jpg'
    )

    if panorama:
        print(f"✓ Panorama created: {panorama.width}x{panorama.height}")

        # Apply equirectangular projection
        print("\nApplying equirectangular projection...")
        projector = EquirectangularProjector(
            output_width=4096,
            output_height=2048
        )
        equirect = projector.project(panorama)
        equirect.save('output/equirectangular.jpg')
        print("✓ Equirectangular image saved")

        # Create cubemap
        print("\nCreating cubemap...")
        cubemap = projector.create_cubemap(equirect, face_size=1024)
        for face_name, face_image in cubemap.items():
            import cv2
            cv2.imwrite(f'output/cubemap_{face_name}.jpg', face_image)
        print("✓ Cubemap faces saved")


if __name__ == '__main__':
    main()

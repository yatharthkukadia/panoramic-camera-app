"""Command-line interface for panoramic camera app"""

import argparse
import sys
from pathlib import Path
from .camera import PanoramicCamera
from .stitcher import PanoramicStitcher
from .projector import EquirectangularProjector
from PIL import Image


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Equirectangular Panoramic Camera App',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Capture images interactively
  python -m panoramic_app capture --num-images 5 --overlap 30

  # Stitch existing images
  python -m panoramic_app stitch --input images_folder --output panorama.jpg

  # Create equirectangular projection
  python -m panoramic_app project --input panorama.jpg --output equirect.jpg
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Capture command
    capture_parser = subparsers.add_parser('capture', help='Capture images from webcam')
    capture_parser.add_argument('--num-images', type=int, default=5,
                               help='Number of images to capture (default: 5)')
    capture_parser.add_argument('--overlap', type=int, default=30,
                               help='Expected overlap percentage (default: 30)')
    capture_parser.add_argument('--camera', type=int, default=0,
                               help='Camera device ID (default: 0)')
    capture_parser.add_argument('--mode', choices=['interactive', 'continuous'],
                               default='interactive',
                               help='Capture mode (default: interactive)')
    capture_parser.add_argument('--delay', type=int, default=500,
                               help='Delay between captures in ms (for continuous mode)')

    # Stitch command
    stitch_parser = subparsers.add_parser('stitch', help='Stitch images into panorama')
    stitch_parser.add_argument('--input', required=True, help='Input directory with images')
    stitch_parser.add_argument('--output', default='panorama.jpg', help='Output panorama path')
    stitch_parser.add_argument('--detector', choices=['sift', 'akaze'], default='sift',
                              help='Feature detector (default: sift)')
    stitch_parser.add_argument('--equirectangular', action='store_true',
                              help='Apply equirectangular projection')

    # Project command
    project_parser = subparsers.add_parser('project', help='Create equirectangular projection')
    project_parser.add_argument('--input', required=True, help='Input panoramic image')
    project_parser.add_argument('--output', required=True, help='Output equirectangular image')
    project_parser.add_argument('--width', type=int, default=4096,
                               help='Output width (default: 4096)')
    project_parser.add_argument('--height', type=int, default=2048,
                               help='Output height (default: 2048)')

    # Parse arguments
    args = parser.parse_args()

    if args.command == 'capture':
        camera = PanoramicCamera(camera_id=args.camera)
        if args.mode == 'interactive':
            camera.capture_images_interactive(args.num_images, args.overlap)
        else:
            camera.capture_images_continuous(args.num_images, args.delay)

        # Create panorama
        panorama = camera.create_panorama(equirectangular=False)
        if panorama:
            panorama.save('panorama.jpg')
            print("Panorama saved as 'panorama.jpg'")

    elif args.command == 'stitch':
        stitcher = PanoramicStitcher(args.input)
        panorama = stitcher.stitch_images(detector=args.detector,
                                         output_path=args.output)

        if args.equirectangular and panorama:
            projector = EquirectangularProjector()
            equirect = projector.project(panorama)
            equirect_path = args.output.replace('.jpg', '_equirect.jpg')
            equirect.save(equirect_path)
            print(f"Equirectangular image saved as '{equirect_path}'")

    elif args.command == 'project':
        if not Path(args.input).exists():
            print(f"Error: Input file not found: {args.input}")
            sys.exit(1)

        projector = EquirectangularProjector(args.width, args.height)
        projector.project_from_file(args.input, args.output)

    else:
        parser.print_help()


if __name__ == '__main__':
    main()

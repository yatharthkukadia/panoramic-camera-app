"""Camera capture module for panoramic imaging"""

import cv2
import numpy as np
from pathlib import Path
from typing import Optional, List
from PIL import Image
import os
from tqdm import tqdm
from .stitcher import PanoramicStitcher


class PanoramicCamera:
    """Captures overlapping images for panoramic stitching."""

    def __init__(self, camera_id: int = 0):
        """
        Initialize the panoramic camera.

        Args:
            camera_id: Camera device ID (0 for default webcam)
        """
        self.camera_id = camera_id
        self.captured_images = []
        self.output_dir = Path('captured_images')
        self.output_dir.mkdir(exist_ok=True)

    def capture_images_interactive(self, num_images: int = 5, overlap_percentage: int = 30) -> List[np.ndarray]:
        """
        Capture images interactively from webcam.

        Args:
            num_images: Number of images to capture
            overlap_percentage: Expected overlap percentage between consecutive images

        Returns:
            List of captured images as numpy arrays
        """
        cap = cv2.VideoCapture(self.camera_id)

        if not cap.isOpened():
            raise RuntimeError(f"Cannot open camera with ID {self.camera_id}")

        self.captured_images = []
        print(f"\nCapturing {num_images} images with {overlap_percentage}% overlap")
        print("Press SPACE to capture, ESC to quit\n")

        try:
            while len(self.captured_images) < num_images:
                ret, frame = cap.read()
                if not ret:
                    print("Failed to read frame")
                    break

                # Resize for display
                display_frame = cv2.resize(frame, (800, 600))

                # Add instruction text
                cv2.putText(display_frame, f"Image {len(self.captured_images) + 1}/{num_images}",
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(display_frame, "SPACE: Capture | ESC: Quit",
                           (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

                cv2.imshow('Panoramic Camera - Capture Mode', display_frame)

                key = cv2.waitKey(1) & 0xFF
                if key == 27:  # ESC
                    print("Capture cancelled")
                    break
                elif key == 32:  # SPACE
                    self.captured_images.append(frame)
                    # Save captured image
                    image_path = self.output_dir / f'image_{len(self.captured_images):03d}.jpg'
                    cv2.imwrite(str(image_path), frame)
                    print(f"✓ Image {len(self.captured_images)} captured and saved")

        finally:
            cap.release()
            cv2.destroyAllWindows()

        print(f"\nCaptured {len(self.captured_images)} images")
        return self.captured_images

    def capture_images_continuous(self, num_images: int = 5, delay_ms: int = 500) -> List[np.ndarray]:
        """
        Capture images continuously at specified intervals.

        Args:
            num_images: Number of images to capture
            delay_ms: Delay between captures in milliseconds

        Returns:
            List of captured images
        """
        cap = cv2.VideoCapture(self.camera_id)

        if not cap.isOpened():
            raise RuntimeError(f"Cannot open camera with ID {self.camera_id}")

        self.captured_images = []
        print(f"\nCapturing {num_images} images at {delay_ms}ms intervals\n")

        try:
            for i in range(num_images):
                ret, frame = cap.read()
                if not ret:
                    print(f"Failed to capture image {i + 1}")
                    break

                self.captured_images.append(frame)
                image_path = self.output_dir / f'image_{i + 1:03d}.jpg'
                cv2.imwrite(str(image_path), frame)
                print(f"✓ Image {i + 1}/{num_images} captured")

                if i < num_images - 1:
                    cv2.waitKey(delay_ms)

        finally:
            cap.release()
            cv2.destroyAllWindows()

        print(f"\nCaptured {len(self.captured_images)} images")
        return self.captured_images

    def preview_images(self):
        """Preview all captured images."""
        if not self.captured_images:
            print("No images captured yet")
            return

        print(f"\nPreviewing {len(self.captured_images)} images")
        print("Press any key to view next image, ESC to exit\n")

        for i, img in enumerate(self.captured_images):
            display_img = cv2.resize(img, (800, 600))
            cv2.putText(display_img, f"Image {i + 1}/{len(self.captured_images)}",
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.imshow('Image Preview', display_img)

            key = cv2.waitKey(0) & 0xFF
            if key == 27:  # ESC
                break

        cv2.destroyAllWindows()

    def create_panorama(self, equirectangular: bool = True, output_path: Optional[str] = None) -> Image.Image:
        """
        Create a panorama from captured images.

        Args:
            equirectangular: Whether to apply equirectangular projection
            output_path: Optional path to save the panorama

        Returns:
            Panorama image as PIL Image
        """
        if not self.captured_images:
            print("No images to stitch")
            return None

        print("\nCreating panorama...")
        stitcher = PanoramicStitcher()
        stitcher.images = self.captured_images
        panorama = stitcher.stitch_images()

        if equirectangular and panorama is not None:
            print("Applying equirectangular projection...")
            from .projector import EquirectangularProjector
            projector = EquirectangularProjector()
            panorama = projector.project(panorama)

        if output_path and panorama is not None:
            panorama.save(output_path)
            print(f"Panorama saved to {output_path}")

        return panorama

    def clear_captured_images(self):
        """Clear all captured images from memory."""
        self.captured_images = []
        print("Captured images cleared")

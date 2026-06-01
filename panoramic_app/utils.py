"""Utility functions for panoramic imaging"""

import cv2
import numpy as np
from PIL import Image
from pathlib import Path


class ImageUtils:
    """Utility functions for image processing."""

    @staticmethod
    def load_image(path: str) -> np.ndarray:
        """
        Load an image from file.

        Args:
            path: Path to image file

        Returns:
            Image as numpy array (BGR)
        """
        img = cv2.imread(path)
        if img is None:
            raise FileNotFoundError(f"Cannot load image: {path}")
        return img

    @staticmethod
    def save_image(image: np.ndarray, path: str):
        """
        Save an image to file.

        Args:
            image: Image as numpy array (BGR)
            path: Output file path
        """
        cv2.imwrite(path, image)
        print(f"Image saved to {path}")

    @staticmethod
    def resize_image(image: np.ndarray, width: int = None, height: int = None,
                    scale: float = None) -> np.ndarray:
        """
        Resize an image.

        Args:
            image: Input image
            width: Target width (maintains aspect ratio if height not specified)
            height: Target height
            scale: Scale factor (0-1)

        Returns:
            Resized image
        """
        h, w = image.shape[:2]

        if scale:
            width = int(w * scale)
            height = int(h * scale)
        elif width and not height:
            height = int((width / w) * h)
        elif height and not width:
            width = int((height / h) * w)

        return cv2.resize(image, (width, height))

    @staticmethod
    def crop_image(image: np.ndarray, x: int, y: int, width: int,
                  height: int) -> np.ndarray:
        """
        Crop an image.

        Args:
            image: Input image
            x, y: Top-left corner coordinates
            width: Crop width
            height: Crop height

        Returns:
            Cropped image
        """
        return image[y:y+height, x:x+width]

    @staticmethod
    def adjust_brightness(image: np.ndarray, factor: float) -> np.ndarray:
        """
        Adjust image brightness.

        Args:
            image: Input image
            factor: Brightness factor (1.0 = no change)

        Returns:
            Adjusted image
        """
        adjusted = np.clip(image.astype(np.float32) * factor, 0, 255)
        return adjusted.astype(np.uint8)

    @staticmethod
    def adjust_contrast(image: np.ndarray, factor: float) -> np.ndarray:
        """
        Adjust image contrast.

        Args:
            image: Input image
            factor: Contrast factor (1.0 = no change)

        Returns:
            Adjusted image
        """
        adjusted = cv2.convertScaleAbs(image.astype(np.float32), alpha=factor, beta=0)
        return np.uint8(adjusted)

    @staticmethod
    def histogram_equalization(image: np.ndarray) -> np.ndarray:
        """
        Apply histogram equalization.

        Args:
            image: Input image (BGR)

        Returns:
            Equalized image
        """
        if len(image.shape) == 3:
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            hsv[:, :, 2] = cv2.equalizeHist(hsv[:, :, 2])
            return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        else:
            return cv2.equalizeHist(image)

    @staticmethod
    def apply_gaussian_blur(image: np.ndarray, kernel_size: int = 5) -> np.ndarray:
        """
        Apply Gaussian blur.

        Args:
            image: Input image
            kernel_size: Kernel size (must be odd)

        Returns:
            Blurred image
        """
        if kernel_size % 2 == 0:
            kernel_size += 1
        return cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)

    @staticmethod
    def detect_edges(image: np.ndarray, threshold1: int = 100,
                    threshold2: int = 200) -> np.ndarray:
        """
        Detect edges using Canny edge detector.

        Args:
            image: Input image
            threshold1: Lower threshold
            threshold2: Upper threshold

        Returns:
            Edge map
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.Canny(gray, threshold1, threshold2)

    @staticmethod
    def pil_to_opencv(pil_image: Image.Image) -> np.ndarray:
        """
        Convert PIL Image to OpenCV format.

        Args:
            pil_image: PIL Image

        Returns:
            OpenCV image (BGR)
        """
        rgb_array = np.array(pil_image)
        return cv2.cvtColor(rgb_array, cv2.COLOR_RGB2BGR)

    @staticmethod
    def opencv_to_pil(cv_image: np.ndarray) -> Image.Image:
        """
        Convert OpenCV image to PIL Image.

        Args:
            cv_image: OpenCV image (BGR)

        Returns:
            PIL Image
        """
        rgb_array = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        return Image.fromarray(rgb_array)

    @staticmethod
    def get_image_info(image: np.ndarray) -> dict:
        """
        Get information about an image.

        Args:
            image: Input image

        Returns:
            Dictionary with image information
        """
        h, w = image.shape[:2]
        channels = 1 if len(image.shape) == 2 else image.shape[2]
        dtype = str(image.dtype)

        return {
            'width': w,
            'height': h,
            'channels': channels,
            'dtype': dtype,
            'size_bytes': image.nbytes
        }

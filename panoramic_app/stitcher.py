"""Image stitching module for panoramic creation"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Optional, Tuple
from PIL import Image
from tqdm import tqdm
from skimage import exposure
from .utils import ImageUtils


class PanoramicStitcher:
    """Stitches overlapping images into a panorama."""

    def __init__(self, image_dir: Optional[str] = None):
        """
        Initialize the panoramic stitcher.

        Args:
            image_dir: Optional directory containing images to stitch
        """
        self.images = []
        self.image_paths = []

        if image_dir:
            self.load_images_from_directory(image_dir)

    def load_images_from_directory(self, directory: str):
        """
        Load images from a directory.

        Args:
            directory: Path to directory containing images
        """
        image_dir = Path(directory)
        if not image_dir.exists():
            raise FileNotFoundError(f"Directory {directory} not found")

        # Load all image files
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
        image_files = sorted([f for f in image_dir.iterdir()
                             if f.suffix.lower() in image_extensions])

        print(f"Loading {len(image_files)} images from {directory}")
        for image_file in tqdm(image_files):
            img = cv2.imread(str(image_file))
            if img is not None:
                self.images.append(img)
                self.image_paths.append(str(image_file))

        print(f"Loaded {len(self.images)} images")

    def detect_features(self, image: np.ndarray, detector: str = 'sift') -> Tuple[List, List]:
        """
        Detect features in an image.

        Args:
            image: Input image
            detector: Feature detector to use ('sift' or 'akaze')

        Returns:
            Tuple of (keypoints, descriptors)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        if detector.lower() == 'sift':
            sift = cv2.SIFT_create()
            keypoints, descriptors = sift.detectAndCompute(gray, None)
        elif detector.lower() == 'akaze':
            akaze = cv2.AKAZE_create()
            keypoints, descriptors = akaze.detectAndCompute(gray, None)
        else:
            raise ValueError(f"Unknown detector: {detector}")

        return keypoints, descriptors

    def match_features(self, desc1: np.ndarray, desc2: np.ndarray,
                       ratio_threshold: float = 0.7) -> List:
        """
        Match features between two images.

        Args:
            desc1: Descriptors from first image
            desc2: Descriptors from second image
            ratio_threshold: Lowe's ratio test threshold

        Returns:
            List of good matches
        """
        if desc1 is None or desc2 is None:
            return []

        bf = cv2.BFMatcher()
        matches = bf.knnMatch(desc1, desc2, k=2)

        good_matches = []
        for match_pair in matches:
            if len(match_pair) == 2:
                m, n = match_pair
                if m.distance < ratio_threshold * n.distance:
                    good_matches.append(m)

        return good_matches

    def estimate_homography(self, kp1: List, kp2: List, matches: List) -> Optional[np.ndarray]:
        """
        Estimate homography matrix between two images.

        Args:
            kp1: Keypoints from first image
            kp2: Keypoints from second image
            matches: List of matches

        Returns:
            Homography matrix or None if estimation fails
        """
        if len(matches) < 4:
            return None

        src_pts = np.float32([kp1[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
        dst_pts = np.float32([kp2[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)

        H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
        return H

    def blend_images(self, img1: np.ndarray, img2: np.ndarray, H: np.ndarray,
                     blend_width: int = 50) -> np.ndarray:
        """
        Blend two images using multi-band blending.

        Args:
            img1: First image
            img2: Second image to warp
            H: Homography matrix
            blend_width: Width of blending region

        Returns:
            Blended panoramic image
        """
        h1, w1 = img1.shape[:2]
        h2, w2 = img2.shape[:2]

        # Warp second image
        pts = np.float32([[0, 0], [w2, 0], [0, h2], [w2, h2]]).reshape(-1, 1, 2)
        dst_pts = cv2.perspectiveTransform(pts, H)

        # Calculate panorama size
        x_min = min(0, dst_pts[0][0][0], dst_pts[2][0][0])
        x_max = max(w1, dst_pts[1][0][0], dst_pts[3][0][0])
        y_min = min(0, dst_pts[0][0][1], dst_pts[1][0][1])
        y_max = max(h1, dst_pts[2][0][1], dst_pts[3][0][1])

        x_min, y_min = int(x_min), int(y_min)
        x_max, y_max = int(x_max), int(y_max)
        pan_width = x_max - x_min
        pan_height = y_max - y_min

        # Create output image
        panorama = np.zeros((pan_height, pan_width, 3), dtype=np.float32)

        # Translation matrix
        T = np.array([[1, 0, -x_min],
                     [0, 1, -y_min],
                     [0, 0, 1]], dtype=np.float32)

        # Warp and place second image
        H_trans = T @ H
        warped = cv2.warpPerspective(img2.astype(np.float32), H_trans,
                                     (pan_width, pan_height))

        # Place first image
        panorama[max(0, -y_min):max(0, -y_min) + h1,
                max(0, -x_min):max(0, -x_min) + w1] = img1.astype(np.float32)

        # Simple linear blend in overlap region
        mask = (warped[:, :, 0] > 0).astype(np.float32)
        overlap_mask = (panorama[:, :, 0] > 0) & (warped[:, :, 0] > 0)

        # Gaussian blend
        if overlap_mask.any():
            for c in range(3):
                panorama[overlap_mask, c] = (panorama[overlap_mask, c] * 0.5 +
                                            warped[overlap_mask, c] * 0.5)

        # Fill remaining warped regions
        no_panorama = (panorama[:, :, 0] == 0) & (warped[:, :, 0] > 0)
        for c in range(3):
            panorama[no_panorama, c] = warped[no_panorama, c]

        return np.uint8(np.clip(panorama, 0, 255))

    def stitch_images(self, detector: str = 'sift', output_path: Optional[str] = None) -> Optional[Image.Image]:
        """
        Stitch all loaded images into a panorama.

        Args:
            detector: Feature detector to use ('sift' or 'akaze')
            output_path: Optional path to save panorama

        Returns:
            Panorama as PIL Image or None if stitching fails
        """
        if len(self.images) < 2:
            print(f"Need at least 2 images, got {len(self.images)}")
            return None

        print(f"\nStitching {len(self.images)} images...")

        # Start with first image
        panorama = self.images[0].copy()

        # Stitch remaining images
        for i in tqdm(range(1, len(self.images))):
            img1 = panorama.copy()
            img2 = self.images[i]

            # Detect features
            kp1, desc1 = self.detect_features(img1, detector)
            kp2, desc2 = self.detect_features(img2, detector)

            if not desc1 is None and not desc2 is None:
                # Match features
                matches = self.match_features(desc1, desc2)

                if len(matches) >= 4:
                    # Estimate homography
                    H = self.estimate_homography(kp1, kp2, matches)

                    if H is not None:
                        # Blend images
                        panorama = self.blend_images(img1, img2, H)
                    else:
                        print(f"Warning: Homography estimation failed for image {i}")
                else:
                    print(f"Warning: Not enough matches found for image {i}")
            else:
                print(f"Warning: Feature detection failed for image {i}")

        # Convert to PIL Image
        panorama_rgb = cv2.cvtColor(panorama, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(panorama_rgb)

        if output_path:
            pil_image.save(output_path)
            print(f"Panorama saved to {output_path}")

        print(f"Panorama size: {pil_image.width}x{pil_image.height}")
        return pil_image

"""Equirectangular projection module"""

import numpy as np
from PIL import Image
import cv2
from typing import Tuple


class EquirectangularProjector:
    """Projects panoramic images to equirectangular format."""

    def __init__(self, output_width: int = 4096, output_height: int = 2048):
        """
        Initialize the equirectangular projector.

        Args:
            output_width: Width of output equirectangular image
            output_height: Height of output equirectangular image
        """
        self.output_width = output_width
        self.output_height = output_height

    def panorama_to_equirectangular(self, image: np.ndarray) -> np.ndarray:
        """
        Convert a panoramic image to equirectangular projection.

        Args:
            image: Input panoramic image as numpy array (BGR)

        Returns:
            Equirectangular projected image
        """
        h, w = image.shape[:2]

        # Create coordinate maps
        x = np.arange(self.output_width)
        y = np.arange(self.output_height)
        X, Y = np.meshgrid(x, y)

        # Equirectangular to 3D coordinates
        theta = (X / self.output_width) * 2 * np.pi  # Longitude
        phi = (Y / self.output_height) * np.pi        # Latitude

        # Convert to 3D spherical coordinates
        x3d = np.sin(phi) * np.cos(theta)
        y3d = np.sin(phi) * np.sin(theta)
        z3d = np.cos(phi)

        # Project back to panoramic space
        # Assume panoramic is cylindrical projection
        panorama_x = ((np.arctan2(y3d, x3d) + np.pi) / (2 * np.pi)) * w
        panorama_y = (np.arccos(np.clip(z3d, -1, 1)) / np.pi) * h

        panorama_x = np.clip(panorama_x, 0, w - 1).astype(np.float32)
        panorama_y = np.clip(panorama_y, 0, h - 1).astype(np.float32)

        # Remap image
        equirect = cv2.remap(image, panorama_x, panorama_y,
                            cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

        return equirect

    def project(self, pil_image: Image.Image, output_width: int = None,
               output_height: int = None) -> Image.Image:
        """
        Project a panoramic image to equirectangular format.

        Args:
            pil_image: Input panoramic image as PIL Image
            output_width: Override default output width
            output_height: Override default output height

        Returns:
            Equirectangular projected image as PIL Image
        """
        if output_width:
            self.output_width = output_width
        if output_height:
            self.output_height = output_height

        # Convert PIL to numpy array
        image_array = np.array(pil_image)
        # Convert RGB to BGR for OpenCV
        image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)

        # Apply equirectangular projection
        equirect_bgr = self.panorama_to_equirectangular(image_bgr)

        # Convert back to RGB and PIL
        equirect_rgb = cv2.cvtColor(equirect_bgr, cv2.COLOR_BGR2RGB)
        equirect_pil = Image.fromarray(equirect_rgb)

        return equirect_pil

    def project_from_file(self, input_path: str, output_path: str,
                         output_width: int = None, output_height: int = None):
        """
        Project an image from file and save result.

        Args:
            input_path: Path to input panoramic image
            output_path: Path to save equirectangular image
            output_width: Output width (optional)
            output_height: Output height (optional)
        """
        img = Image.open(input_path)
        equirect = self.project(img, output_width, output_height)
        equirect.save(output_path)
        print(f"Equirectangular image saved to {output_path}")

    def create_cubemap(self, pil_image: Image.Image, face_size: int = 1024) -> dict:
        """
        Create cubemap faces from equirectangular image.

        Args:
            pil_image: Equirectangular image as PIL Image
            face_size: Size of each cube face

        Returns:
            Dictionary with cube faces (front, back, left, right, top, bottom)
        """
        image_array = np.array(pil_image)
        image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        h, w = image_bgr.shape[:2]

        faces = {}

        # Define face projections
        face_configs = {
            'front': (0, 0, 1),      # +Z
            'back': (np.pi, 0, -1),  # -Z
            'left': (-np.pi/2, 0, 1), # -X
            'right': (np.pi/2, 0, 1), # +X
            'top': (0, -np.pi/2, 1),  # +Y
            'bottom': (0, np.pi/2, 1) # -Y
        }

        for face_name, (yaw, pitch, _) in face_configs.items():
            face = self._create_cube_face(image_bgr, face_size, yaw, pitch)
            faces[face_name] = face

        return faces

    def _create_cube_face(self, equirect: np.ndarray, face_size: int,
                         yaw: float, pitch: float) -> np.ndarray:
        """
        Create a single cube face from equirectangular image.

        Args:
            equirect: Equirectangular image
            face_size: Size of output face
            yaw: Yaw rotation in radians
            pitch: Pitch rotation in radians

        Returns:
            Cube face as numpy array
        """
        h, w = equirect.shape[:2]
        face = np.zeros((face_size, face_size, 3), dtype=np.uint8)

        for j in range(face_size):
            for i in range(face_size):
                # Normalize coordinates to [-1, 1]
                x = 2 * i / face_size - 1
                y = 2 * j / face_size - 1

                # Apply face rotation and convert to spherical coordinates
                theta, phi = self._cube_to_equirect(x, y, yaw, pitch)

                # Convert to equirectangular image coordinates
                px = int((theta / (2 * np.pi)) * w) % w
                py = int((phi / np.pi) * h) % h

                face[j, i] = equirect[py, px]

        return face

    def _cube_to_equirect(self, x: float, y: float, yaw: float,
                         pitch: float) -> Tuple[float, float]:
        """
        Convert cube face coordinates to equirectangular coordinates.

        Args:
            x, y: Normalized cube face coordinates [-1, 1]
            yaw, pitch: Face rotation angles

        Returns:
            Tuple of (theta, phi) in equirectangular space
        """
        # Create 3D point on cube face
        z = 1.0
        x3d = x * z
        y3d = y * z
        z3d = z

        # Apply rotations
        cos_yaw = np.cos(yaw)
        sin_yaw = np.sin(yaw)
        cos_pitch = np.cos(pitch)
        sin_pitch = np.sin(pitch)

        # Yaw rotation (around Y axis)
        x_rot = x3d * cos_yaw + z3d * sin_yaw
        y_rot = y3d
        z_rot = -x3d * sin_yaw + z3d * cos_yaw

        # Pitch rotation (around X axis)
        x_final = x_rot
        y_final = y_rot * cos_pitch - z_rot * sin_pitch
        z_final = y_rot * sin_pitch + z_rot * cos_pitch

        # Normalize
        r = np.sqrt(x_final**2 + y_final**2 + z_final**2)
        x_final /= r
        y_final /= r
        z_final /= r

        # Convert to equirectangular
        theta = np.arctan2(y_final, x_final)
        phi = np.arccos(np.clip(z_final, -1, 1))

        return theta, phi

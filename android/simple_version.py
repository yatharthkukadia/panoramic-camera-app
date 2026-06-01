"""Simplified Panoramic Camera for basic Android functionality"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image as KivyImage
from kivy.garden.camera import Camera
from kivy.core.window import Window
from kivy.uix.image import Image as ImageWidget

import cv2
import numpy as np
from pathlib import Path
from datetime import datetime

Window.size = (1080, 1920)


class SimplePanoramicApp(App):
    """Simplified panoramic camera for Android."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.captured_frames = []
        self.camera = None
        self.frame_count = 0
        self.storage_path = Path('/sdcard/DCIM/Panoramic')
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def build(self):
        """Build main UI."""
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # Title
        layout.add_widget(Label(text='Panoramic Camera', size_hint_y=0.1, font_size='24sp'))

        # Camera
        self.camera = Camera(play=True)
        layout.add_widget(self.camera)

        # Status
        self.status = Label(text='Ready', size_hint_y=0.15, color=(0, 1, 0, 1))
        layout.add_widget(self.status)

        # Buttons
        button_layout = BoxLayout(spacing=10, size_hint_y=0.15)
        
        capture_btn = Button(text='Capture', background_color=(0.2, 0.6, 0.8, 1))
        capture_btn.bind(on_press=self.capture_frame)
        button_layout.add_widget(capture_btn)

        stitch_btn = Button(text='Create Panorama', background_color=(0.2, 0.8, 0.2, 1))
        stitch_btn.bind(on_press=self.create_panorama)
        button_layout.add_widget(stitch_btn)

        clear_btn = Button(text='Clear', background_color=(0.8, 0.2, 0.2, 1))
        clear_btn.bind(on_press=self.clear_frames)
        button_layout.add_widget(clear_btn)

        layout.add_widget(button_layout)

        return layout

    def capture_frame(self, instance):
        """Capture a frame from camera."""
        try:
            filename = str(self.storage_path / f'frame_{self.frame_count:03d}.png')
            self.camera.export_to_png(filename)
            
            img = cv2.imread(filename)
            if img is not None:
                # Resize for faster processing
                img = cv2.resize(img, (640, 480))
                self.captured_frames.append(img)
                self.frame_count += 1
                self.status.text = f'Frames: {self.frame_count}'
                self.status.color = (0, 1, 0, 1)
        except Exception as e:
            self.status.text = f'Error: {str(e)[:30]}'
            self.status.color = (1, 0, 0, 1)

    def create_panorama(self, instance):
        """Stitch frames into panorama."""
        if len(self.captured_frames) < 2:
            self.status.text = 'Need 2+ images'
            self.status.color = (1, 1, 0, 1)
            return

        self.status.text = 'Stitching...'
        self.status.color = (1, 1, 0, 1)

        try:
            panorama = self.stitch()
            if panorama is not None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                out_path = str(self.storage_path / f'panorama_{timestamp}.jpg')
                cv2.imwrite(out_path, panorama)
                self.status.text = 'Saved!'
                self.status.color = (0, 1, 0, 1)
        except Exception as e:
            self.status.text = f'Error: {str(e)[:20]}'
            self.status.color = (1, 0, 0, 1)

    def stitch(self) -> np.ndarray:
        """Simple panorama stitching."""
        sift = cv2.SIFT_create()
        panorama = self.captured_frames[0].copy()

        for i in range(1, len(self.captured_frames)):
            img1 = panorama.copy()
            img2 = self.captured_frames[i]

            gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

            kp1, desc1 = sift.detectAndCompute(gray1, None)
            kp2, desc2 = sift.detectAndCompute(gray2, None)

            if desc1 is None or desc2 is None:
                continue

            bf = cv2.BFMatcher()
            matches = bf.knnMatch(desc1, desc2, k=2)

            good = [m for m, n in matches if m.distance < 0.7 * n.distance]

            if len(good) >= 4:
                src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
                dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
                H, _ = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)

                if H is not None:
                    panorama = self.blend(img1, img2, H)

        return panorama

    def blend(self, img1: np.ndarray, img2: np.ndarray, H: np.ndarray) -> np.ndarray:
        """Blend two images."""
        h1, w1 = img1.shape[:2]
        h2, w2 = img2.shape[:2]

        pts = np.float32([[0, 0], [w2, 0], [0, h2], [w2, h2]]).reshape(-1, 1, 2)
        dst_pts = cv2.perspectiveTransform(pts, H)

        x_min, x_max = int(min(0, dst_pts[0][0][0], dst_pts[2][0][0])), int(max(w1, dst_pts[1][0][0], dst_pts[3][0][0]))
        y_min, y_max = int(min(0, dst_pts[0][0][1], dst_pts[1][0][1])), int(max(h1, dst_pts[2][0][1], dst_pts[3][0][1]))

        panorama = np.zeros((y_max - y_min, x_max - x_min, 3), dtype=np.uint8)
        T = np.array([[1, 0, -x_min], [0, 1, -y_min], [0, 0, 1]], dtype=np.float32)
        H_trans = T @ H
        warped = cv2.warpPerspective(img2, H_trans, (x_max - x_min, y_max - y_min))

        y_off, x_off = max(0, -y_min), max(0, -x_min)
        panorama[y_off:y_off + h1, x_off:x_off + w1] = img1

        mask = warped[:, :, 0] > 0
        for c in range(3):
            panorama[mask, c] = (panorama[mask, c] * 0.5 + warped[mask, c] * 0.5).astype(np.uint8)

        return panorama

    def clear_frames(self, instance):
        """Clear all frames."""
        self.captured_frames = []
        self.frame_count = 0
        self.status.text = 'Cleared'
        self.status.color = (1, 1, 0, 1)


if __name__ == '__main__':
    SimplePanoramicApp().run()

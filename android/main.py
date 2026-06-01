"""Kivy-based Android panoramic camera app"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.uix.slider import Slider
from kivy.garden.camera import Camera
from kivy.core.window import Window
from kivy.garden.matplotlib.backend_kivyagg import FigureCanvasKivyAgg
from kivy.uix.scrollview import ScrollView
from kivy.uix.image import Image as KivyImage

import cv2
import numpy as np
import os
from datetime import datetime
from pathlib import Path

# Set window size for testing
Window.size = (1080, 1920)


class PanoramicCameraApp(App):
    """Main Kivy application for panoramic camera."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.captured_frames = []
        self.camera_instance = None
        self.is_capturing = False
        self.image_counter = 0
        self.storage_path = Path('/sdcard/DCIM/Panoramic')
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def build(self):
        """Build the main UI."""
        main_layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        # Title
        title = Label(
            text='[b]Panoramic Camera[/b]',
            markup=True,
            size_hint_y=0.1,
            font_size='24sp'
        )
        main_layout.add_widget(title)

        # Camera view
        camera_layout = BoxLayout(size_hint_y=0.6)
        self.camera_instance = Camera(play=True)
        camera_layout.add_widget(self.camera_instance)
        main_layout.add_widget(camera_layout)

        # Status label
        self.status_label = Label(
            text='Ready to capture',
            size_hint_y=0.1,
            color=(0, 1, 0, 1)
        )
        main_layout.add_widget(self.status_label)

        # Controls layout
        controls_layout = GridLayout(cols=2, spacing=10, size_hint_y=0.2)

        # Capture button
        capture_btn = Button(
            text='Capture Image',
            background_color=(0.2, 0.6, 0.8, 1)
        )
        capture_btn.bind(on_press=self.on_capture_press)
        controls_layout.add_widget(capture_btn)

        # Clear button
        clear_btn = Button(
            text='Clear All',
            background_color=(0.8, 0.2, 0.2, 1)
        )
        clear_btn.bind(on_press=self.on_clear_press)
        controls_layout.add_widget(clear_btn)

        # Stitch button
        stitch_btn = Button(
            text='Create Panorama',
            background_color=(0.2, 0.8, 0.2, 1)
        )
        stitch_btn.bind(on_press=self.on_stitch_press)
        controls_layout.add_widget(stitch_btn)

        # Settings button
        settings_btn = Button(
            text='Settings',
            background_color=(0.8, 0.8, 0.2, 1)
        )
        settings_btn.bind(on_press=self.on_settings_press)
        controls_layout.add_widget(settings_btn)

        main_layout.add_widget(controls_layout)

        return main_layout

    def on_capture_press(self, instance):
        """Handle capture button press."""
        if self.camera_instance:
            # Get current frame from camera
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'{self.storage_path}/frame_{self.image_counter:03d}_{timestamp}.png'
            
            # Capture the frame
            self.camera_instance.export_to_png(filename)
            
            # Load the image
            img = cv2.imread(filename)
            if img is not None:
                self.captured_frames.append(img)
                self.image_counter += 1
                self.status_label.text = f'Captured {self.image_counter} images'
                self.status_label.color = (0, 1, 0, 1)

    def on_clear_press(self, instance):
        """Handle clear button press."""
        self.captured_frames = []
        self.image_counter = 0
        self.status_label.text = 'All images cleared'
        self.status_label.color = (1, 1, 0, 1)

    def on_stitch_press(self, instance):
        """Handle stitch button press."""
        if len(self.captured_frames) < 2:
            self.status_label.text = 'Need at least 2 images'
            self.status_label.color = (1, 0, 0, 1)
            return

        self.status_label.text = 'Creating panorama...'
        self.status_label.color = (1, 1, 0, 1)
        
        try:
            panorama = self.stitch_images()
            if panorama is not None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_path = f'{self.storage_path}/panorama_{timestamp}.jpg'
                cv2.imwrite(output_path, panorama)
                self.status_label.text = f'Panorama saved!'
                self.status_label.color = (0, 1, 0, 1)
        except Exception as e:
            self.status_label.text = f'Error: {str(e)[:30]}'
            self.status_label.color = (1, 0, 0, 1)

    def on_settings_press(self, instance):
        """Handle settings button press."""
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        # Resolution setting
        res_layout = BoxLayout(size_hint_y=0.2)
        res_layout.add_widget(Label(text='Resolution:', size_hint_x=0.3))
        resolution_spinner = Spinner(
            text='High',
            values=('Low', 'Medium', 'High'),
            size_hint_x=0.7
        )
        res_layout.add_widget(resolution_spinner)
        content.add_widget(res_layout)

        # Overlap setting
        overlap_layout = BoxLayout(size_hint_y=0.2)
        overlap_layout.add_widget(Label(text='Overlap %:', size_hint_x=0.3))
        overlap_slider = Slider(
            min=10,
            max=60,
            value=30,
            size_hint_x=0.7
        )
        overlap_layout.add_widget(overlap_slider)
        content.add_widget(overlap_layout)

        # Close button
        close_btn = Button(text='Close', size_hint_y=0.2)
        content.add_widget(close_btn)

        popup = Popup(
            title='Settings',
            content=content,
            size_hint=(0.9, 0.6)
        )
        close_btn.bind(on_press=popup.dismiss)
        popup.open()

    def stitch_images(self) -> np.ndarray:
        """Stitch captured images into panorama."""
        if len(self.captured_frames) < 2:
            return None

        sift = cv2.SIFT_create()
        panorama = self.captured_frames[0].copy()

        for i in range(1, len(self.captured_frames)):
            img1 = panorama.copy()
            img2 = self.captured_frames[i]

            # Detect and match features
            kp1, desc1 = sift.detectAndCompute(cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY), None)
            kp2, desc2 = sift.detectAndCompute(cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY), None)

            if desc1 is None or desc2 is None:
                continue

            # Match features
            bf = cv2.BFMatcher()
            matches = bf.knnMatch(desc1, desc2, k=2)

            good_matches = []
            for match_pair in matches:
                if len(match_pair) == 2:
                    m, n = match_pair
                    if m.distance < 0.7 * n.distance:
                        good_matches.append(m)

            if len(good_matches) >= 4:
                # Calculate homography
                src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
                dst_pts = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)

                H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)

                if H is not None:
                    panorama = self.blend_images(img1, img2, H)

        return panorama

    def blend_images(self, img1: np.ndarray, img2: np.ndarray, H: np.ndarray) -> np.ndarray:
        """Blend two images."""
        h1, w1 = img1.shape[:2]
        h2, w2 = img2.shape[:2]

        # Warp second image
        pts = np.float32([[0, 0], [w2, 0], [0, h2], [w2, h2]]).reshape(-1, 1, 2)
        dst_pts = cv2.perspectiveTransform(pts, H)

        x_min = int(min(0, dst_pts[0][0][0], dst_pts[2][0][0]))
        x_max = int(max(w1, dst_pts[1][0][0], dst_pts[3][0][0]))
        y_min = int(min(0, dst_pts[0][0][1], dst_pts[1][0][1]))
        y_max = int(max(h1, dst_pts[2][0][1], dst_pts[3][0][1]))

        pan_width = x_max - x_min
        pan_height = y_max - y_min

        panorama = np.zeros((pan_height, pan_width, 3), dtype=np.uint8)

        T = np.array([[1, 0, -x_min], [0, 1, -y_min], [0, 0, 1]], dtype=np.float32)
        H_trans = T @ H
        warped = cv2.warpPerspective(img2, H_trans, (pan_width, pan_height))

        y_offset = max(0, -y_min)
        x_offset = max(0, -x_min)
        panorama[y_offset:y_offset + h1, x_offset:x_offset + w1] = img1

        mask = warped[:, :, 0] > 0
        for c in range(3):
            panorama[mask, c] = (panorama[mask, c] * 0.5 + warped[mask, c] * 0.5).astype(np.uint8)

        return panorama


if __name__ == '__main__':
    PanoramicCameraApp().run()

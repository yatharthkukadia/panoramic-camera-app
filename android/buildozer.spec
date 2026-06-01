[app]
title = Panoramic Camera
package.name = panoramic
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 1.0.0
requirements = python3,kivy,opencv-python,numpy,pillow

orientation = portrait
fullscreen = 0
android.permissions = CAMERA,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 31
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True

android.features = android.hardware.camera,android.hardware.camera.autofocus

# iOS configuration (optional)
ios.kivy_ios_dir = ../kivy-ios
ios.locales = en

log_level = 2
warn_on_root = 1

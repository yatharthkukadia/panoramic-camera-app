"""Setup configuration for panoramic camera app"""

from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as fh:
    long_description = fh.read()

setup(
    name='panoramic-camera-app',
    version='1.0.0',
    author='Yatharth Kukadia',
    description='Equirectangular panoramic camera app for capturing and stitching overlapping images',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yatharthkukadia/panoramic-camera-app',
    packages=find_packages(),
    classifiers=[
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Multimedia :: Graphics :: Viewers',
        'Topic :: Multimedia :: Video :: Capture',
    ],
    python_requires='>=3.8',
    install_requires=[
        'opencv-python>=4.5.0',
        'numpy>=1.19.0',
        'Pillow>=8.0.0',
        'scikit-image>=0.18.0',
        'scikit-learn>=0.24.0',
        'matplotlib>=3.3.0',
        'tqdm>=4.50.0',
    ],
    entry_points={
        'console_scripts': [
            'panoramic-app=panoramic_app.__main__:main',
        ],
    },
)

# Video Hat Overlay Tool

A Python CLI tool that processes an MP4 video, detects a person's head, and overlays a spinning hat with a pseudo-3D rotation effect.

## Features

- Extract clean frames from video
- Extract motion-vector visualization frames
- Face detection using OpenCV Haar cascades
- Hat overlay with pseudo-3D spinning animation
- Automatic background removal from hat image
- Frame boundary clipping for edge cases

## Requirements

- Python 3
- ffmpeg (for motion vector extraction and video assembly)
- Dependencies: opencv-python, pillow, numpy

## Installation

```bash
python3 -m venv venv
source venv/bin/activate
pip install opencv-python pillow numpy
```

## Usage

```bash
source venv/bin/activate
python main.py <input.mp4>
```

## Output

| Directory | Description |
|-----------|-------------|
| `frames_clean/` | Original extracted frames |
| `frames_mv/` | Motion-vector visualization frames |
| `out_frames/` | Processed frames with hat overlay |
| `output.mp4` | Final video with spinning hat |

## How It Works

### 1. Frame Extraction
Extracts all frames from the input video into `frames_clean/`.

### 2. Motion Vector Extraction
Uses ffmpeg to visualize motion vectors and saves them to `frames_mv/`. Motion vectors show the direction and magnitude of movement between frames, represented as small arrows overlaid on the video.

**Example motion vector frame:**

![Motion Vector Example](mv_example.png)

The lines/arrows indicate pixel movement direction between frames. Dense vectors appear on moving objects (face, body) while static areas have fewer vectors.

### 3. Face Detection
Scans all frames to find the largest face. This position is used for consistent hat placement.

### 4. Hat Overlay
- Loads `hat.jpg` and removes the background
- Scales hat relative to detected face width
- Applies pseudo-3D rotation by scaling width with `cos(angle)`
- Places hat above the detected head position
- Clips hat to frame boundaries when near edges

### 5. Video Reassembly
Combines processed frames into `output.mp4` at the original frame rate.

## Configuration

| Parameter | Value | Location |
|-----------|-------|----------|
| Rotation speed | 5 full rotations | `main.py:59` |
| Hat scale | 1.5x face width | `main.py:55` |
| Background tolerance | 60 | `main.py:41` |

## Files

```
project/
├── main.py           # Main script (150 lines)
├── hat.jpg           # Hat image
├── venv/             # Virtual environment
├── frames_clean/     # Original frames
├── frames_mv/        # Motion vector frames
├── out_frames/       # Processed frames
├── output.mp4        # Final output
├── PRD.md            # Product requirements
└── README.md         # This file
```

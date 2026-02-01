# PRD: Video Hat Overlay Tool

## Overview
A Python CLI tool that processes an MP4 video, detects a person's head, and overlays a spinning hat above it with a pseudo-3D rotation effect.

---

## Input
- **MP4 video file** (passed as command-line argument)

## Output
- **output.mp4** — Final video with spinning hat overlay
- **frames_clean/** — Extracted original frames (stored)
- **frames_mv/** — Motion-vector visualization frames (stored, untouched)
- **out_frames/** — Processed frames with hat overlay

---

## Functional Requirements

### 1. Frame Extraction
- Extract all frames from input video to `frames_clean/`
- Extract motion-vector visualization frames to `frames_mv/` using ffmpeg
- Motion-vector frames are for reference only, not modified

### 2. Head Detection
- Use simple face detection (OpenCV Haar cascades)
- Detect the main person's head position per frame
- If no face detected, use last known position (basic fallback)

### 3. Hat Overlay
- Use provided `hat.jpg` (dark top hat with red band)
- Remove background from hat image (gradient removal/transparency)
- Place hat **above** the detected head (with vertical offset)
- Hat stays centered horizontally above the head
- Scale hat size relative to detected face width

### 4. Hat Animation (Pseudo-3D Spin)
- Hat rotates around its own vertical axis
- Simulated by scaling hat width using `cos(angle)`
- When `cos(angle) = 1`: hat at full width (front view)
- When `cos(angle) = 0`: hat compressed to a line (side view)
- Rotation speed: continuous across all frames

### 5. Video Reassembly
- Combine processed frames from `out_frames/` into `output.mp4`
- Preserve original frame rate

---

## Non-Functional Requirements

| Requirement | Specification |
|-------------|---------------|
| Language | Python 3 |
| Environment | Virtual environment (venv) |
| Code limit | Maximum 150 lines |
| Dependencies | opencv-python, pillow, numpy |
| External tool | ffmpeg (for motion vectors & video assembly) |

---

## Directory Structure
```
project/
├── main.py              # Main script (<150 lines)
├── venv/                # Virtual environment
├── frames_clean/        # Original extracted frames
├── frames_mv/           # Motion-vector frames
├── out_frames/          # Frames with hat overlay
└── output.mp4           # Final output video
```

---

## Flow Diagram
```
[input.mp4]
     │
     ├──► Extract clean frames ──► frames_clean/
     │
     ├──► Extract MV frames ──► frames_mv/ (stored only)
     │
     ▼
[Face Detection per frame]
     │
     ▼
[Place hat above head + pseudo-3D spin]
     │
     ▼
[Save to out_frames/]
     │
     ▼
[Reassemble with ffmpeg]
     │
     ▼
[output.mp4]
```

---

## Questions / Assumptions

1. ~~**Hat image**: Script will generate a simple brown top-hat shape.~~ **RESOLVED**: Using provided `hat.jpg`
2. **Rotation speed**: Default is 5 full rotations over the video duration.
3. **Hat size**: Scaled relative to detected face width.
4. **No audio**: Output video will not include audio.

---

## Acceptance Criteria
- [ ] Script runs with: `python main.py input.mp4`
- [ ] Clean frames saved to `frames_clean/`
- [ ] Motion-vector frames saved to `frames_mv/`
- [ ] Hat appears above detected head in output
- [ ] Hat has spinning pseudo-3D effect
- [ ] Final video saved as `output.mp4`
- [ ] Code is under 150 lines

#!/usr/bin/env python3
import cv2, os, sys, subprocess, math
import numpy as np
from PIL import Image

DIRS = ['frames_clean', 'frames_mv', 'out_frames']
HAT_PATH = 'hat.jpg'

def setup_dirs():
    for d in DIRS:
        os.makedirs(d, exist_ok=True)


def extract_clean_frames(video_path):
    cap = cv2.VideoCapture(video_path)
    fps, idx = cap.get(cv2.CAP_PROP_FPS), 0
    while True:
        ret, frame = cap.read()
        if not ret: break
        cv2.imwrite(f'frames_clean/frame_{idx:04d}.png', frame)
        idx += 1
    cap.release()
    return fps, idx

def extract_mv_frames(video_path):
    subprocess.run(['ffmpeg', '-flags2', '+export_mvs', '-i', video_path,
        '-vf', 'codecview=mv=pf+bf+bb', '-an', 'frames_mv/frame_%04d.png', '-y'], capture_output=True)

def load_hat():
    img = Image.open(HAT_PATH).convert('RGBA')
    data = np.array(img)
    # Sample corners for background color, use higher tolerance
    corners = [data[0,0,:3], data[0,-1,:3], data[-1,0,:3], data[-1,-1,:3]]
    bg_color = np.mean(corners, axis=0).astype(int)
    mask = np.all(np.abs(data[:, :, :3].astype(int) - bg_color) < 60, axis=2)
    data[mask, 3] = 0
    return Image.fromarray(data)

def detect_face(frame, cascade):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = cascade.detectMultiScale(gray, 1.1, 4, minSize=(30, 30))
    if len(faces) > 0:
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        return (x + w // 2, y, w)
    return None


def apply_hat(frame_path, hat_img, face_data, frame_idx, total_frames, out_path, max_face_w):
    """Place spinning hat above head with clipping."""
    frame = Image.open(frame_path).convert('RGBA')
    frame_w, frame_h = frame.size
    cx, top_y, _ = face_data

    # Scale hat to max face width (consistent size)
    hat_w = int(max_face_w * 1.5)
    hat_h = int(hat_img.height * (hat_w / hat_img.width))

    # Pseudo-3D rotation: scale width with cos
    angle = (frame_idx / total_frames) * 2 * math.pi * 5  # 5 rotations
    scale_x = abs(math.cos(angle))
    scale_x = max(scale_x, 0.1)

    new_w = max(int(hat_w * scale_x), 1)
    hat_scaled = hat_img.resize((new_w, hat_h), Image.LANCZOS)

    # Position above head (lower so hat is visible)
    x = cx - new_w // 2
    y = top_y - hat_h // 2

    # Clip hat to frame boundaries
    crop_left = max(0, -x)
    crop_top = max(0, -y)
    crop_right = max(0, (x + new_w) - frame_w)
    crop_bottom = max(0, (y + hat_h) - frame_h)

    if crop_left or crop_top or crop_right or crop_bottom:
        hat_scaled = hat_scaled.crop((crop_left, crop_top, new_w - crop_right, hat_h - crop_bottom))
        x, y = max(0, x), max(0, y)

    if hat_scaled.width > 0 and hat_scaled.height > 0:
        frame.paste(hat_scaled, (x, y), hat_scaled)
    frame.convert('RGB').save(out_path)


def reassemble_video(fps, output_path):
    subprocess.run(['ffmpeg', '-framerate', str(fps), '-i', 'out_frames/frame_%04d.png',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', output_path, '-y'], capture_output=True)


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <input.mp4>")
        sys.exit(1)

    video_path = sys.argv[1]
    if not os.path.exists(video_path):
        print(f"Error: {video_path} not found")
        sys.exit(1)

    setup_dirs()

    print("Extracting clean frames...")
    fps, total_frames = extract_clean_frames(video_path)
    print(f"  Extracted {total_frames} frames at {fps} fps")

    print("Extracting motion vector frames...")
    extract_mv_frames(video_path)

    print("Loading hat image...")
    hat_img = load_hat()

    print("Finding largest face...")
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    best_face = None

    for i in range(total_frames):
        frame = cv2.imread(f'frames_clean/frame_{i:04d}.png')
        face = detect_face(frame, cascade)
        if face and (best_face is None or face[2] > best_face[2]):
            best_face = face

    if best_face is None:
        frame = cv2.imread('frames_clean/frame_0000.png')
        h, w = frame.shape[:2]
        best_face = (w // 2, h // 4, w // 4)

    print(f"  Largest face at ({best_face[0]}, {best_face[1]}), width: {best_face[2]}px")
    print("Processing frames...")

    for i in range(total_frames):
        frame_path = f'frames_clean/frame_{i:04d}.png'
        apply_hat(frame_path, hat_img, best_face, i, total_frames, f'out_frames/frame_{i:04d}.png', best_face[2])

        if (i + 1) % 10 == 0:
            print(f"  Processed {i + 1}/{total_frames} frames")

    print("Reassembling video...")
    reassemble_video(fps, 'output.mp4')
    print("Done! Output saved to output.mp4")


if __name__ == '__main__':
    main()

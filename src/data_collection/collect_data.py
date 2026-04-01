"""
collect_data.py
===============
Reads images from data/raw/<letter>/ folders, extracts MediaPipe
hand landmarks, normalizes them, and saves to data/raw/landmarks.csv.

Normalization applied (42 features: x,y only):
  Wrist-relative + max-abs scaling. Matches external keypoint.csv method:
  subtract wrist (landmark 0), then divide all values by max absolute value.
  Result is in [-1, 1]. Z dropped (webcam depth is estimated noise).

Usage:
    python src/data_collection/collect_data.py
"""

import os
import csv
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

# Paths
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RAW_DIR = os.path.join(BASE_DIR, 'data', 'raw')
MODEL_PATH = os.path.join(BASE_DIR, 'data', 'hand_landmarker.task')
OUTPUT_CSV = os.path.join(RAW_DIR, 'landmarks.csv')

# MediaPipe HandLandmarker setup
options = vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    num_hands=1,
    min_hand_detection_confidence=0.3
)

detector = vision.HandLandmarker.create_from_options(options)

# Build CSV header: x0, y0, x1, y1, ..., x20, y20, label (42 features)
HEADER = []
for i in range(21):
    HEADER.extend([f'x{i}', f'y{i}'])
HEADER.append('label')


def normalize(hand):
    """
    Matches external keypoint.csv normalization (pre_process_landmark):
      1. Wrist-relative: subtract landmark 0 so x0=y0=0
      2. Max-abs: divide all 42 values by the largest absolute value → [-1, 1]
    Returns 42 floats [x0, y0, x1, y1, ..., x20, y20] or None if degenerate.
    """
    base_x, base_y = hand[0].x, hand[0].y
    rel = [(lm.x - base_x, lm.y - base_y) for lm in hand]

    flat = [v for pair in rel for v in pair]
    max_val = max(abs(v) for v in flat)
    if max_val == 0:
        return None

    return [v / max_val for v in flat]


def extract_landmarks(image_path):
    """Return normalized 42-value list or None if no hand detected."""
    try:
        img = mp.Image.create_from_file(image_path)
    except Exception:
        return None

    result = detector.detect(img)

    if not result.hand_landmarks:
        return None

    return normalize(result.hand_landmarks[0])


def main():
    letters = sorted([
        d for d in os.listdir(RAW_DIR)
        if os.path.isdir(os.path.join(RAW_DIR, d))
    ])

    if not letters:
        print("No letter folders found in data/raw/")
        return

    print(f"Found letter folders: {letters}")

    rows = []
    for letter in letters:
        letter_dir = os.path.join(RAW_DIR, letter)
        images = [f for f in os.listdir(letter_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        success = 0
        skipped = 0

        for img_file in images:
            landmarks = extract_landmarks(os.path.join(letter_dir, img_file))
            if landmarks:
                rows.append(landmarks + [letter])
                success += 1
            else:
                skipped += 1

        print(f"  {letter}: {success} extracted, {skipped} skipped (no hand detected)")

    # Write CSV
    with open(OUTPUT_CSV, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerows(rows)

    print(f"\nSaved {len(rows)} samples to {OUTPUT_CSV}")


if __name__ == '__main__':
    main()

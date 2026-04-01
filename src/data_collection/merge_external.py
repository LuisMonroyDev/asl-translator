"""
merge_external.py
=================
Merges filtered rows from the external keypoint.csv dataset into
the project's existing landmarks.csv, preserving all existing data.

External format:  label(numeric), x0,y0,x1,y1,...,x20,y20  (no header)
Project format:   x0,y0,x1,y1,...,x20,y20,label(letter)    (has header)

Includes all static letters A-Z except:
  - J  (label 9)  — requires motion
  - Z  (label 25) — requires motion

Usage:
    python src/data_collection/merge_external.py
"""

import os
import csv

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LANDMARKS_CSV = os.path.join(BASE_DIR, 'data', 'raw', 'landmarks.csv')
EXTERNAL_CSV  = os.path.join(BASE_DIR, 'data', 'external', 'keypoint.csv')

# All static letters A-Z. Exclude J=9 and Z=25 (motion signs).
LABEL_MAP = {
    0: 'A',  1: 'B',  2: 'C',  3: 'D',  4: 'E',
    5: 'F',  6: 'G',  7: 'H',  8: 'I',  10: 'K',
    11: 'L', 12: 'M', 13: 'N', 14: 'O', 15: 'P',
    16: 'Q', 17: 'R', 18: 'S', 19: 'T', 20: 'U',
    21: 'V', 22: 'W', 23: 'X', 24: 'Y'
}
ALLOWED = set(LABEL_MAP.keys())


def main():
    # Count existing rows before merge
    with open(LANDMARKS_CSV, 'r') as f:
        existing_count = sum(1 for _ in f) - 1  # subtract header
    print(f"Existing rows in landmarks.csv: {existing_count}")

    # Read and filter external CSV
    rows_to_add = []
    skipped = 0
    per_letter = {letter: 0 for letter in LABEL_MAP.values()}

    with open(EXTERNAL_CSV, 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            numeric_label = int(row[0])
            if numeric_label not in ALLOWED:
                skipped += 1
                continue

            letter = LABEL_MAP[numeric_label]
            # External: [label, x0, y0, ..., x20, y20]
            # Project:  [x0, y0, ..., x20, y20, label]
            features = row[1:]   # 42 values
            rows_to_add.append(features + [letter])
            per_letter[letter] += 1

    # Append to existing landmarks.csv
    with open(LANDMARKS_CSV, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(rows_to_add)

    # Report
    print(f"\nRows added per letter:")
    for letter in sorted(per_letter):
        print(f"  {letter}: {per_letter[letter]}")

    print(f"\nRows skipped (excluded labels): {skipped}")
    print(f"Total new rows added: {len(rows_to_add)}")
    print(f"New total in landmarks.csv: {existing_count + len(rows_to_add)}")


if __name__ == '__main__':
    main()

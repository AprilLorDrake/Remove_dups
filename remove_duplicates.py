import os
import shutil
from collections import defaultdict

# Prompt user for folder to scan and exclusion folder
scan_folder = input('Enter the folder to scan for duplicates: ').strip()
exclusion_folder = input('Enter the exclusion folder path: ').strip()
temp_folder = r'C:\FilesTemp'

# Create temp folder if it doesn't exist
os.makedirs(temp_folder, exist_ok=True)

# Dictionary to track files by (name, size)
file_map = defaultdict(list)

# Walk through the scan folder recursively
for root, dirs, files in os.walk(scan_folder):
    for file in files:
        file_path = os.path.join(root, file)
        # Skip files in the exclusion folder
        if os.path.commonpath([file_path, exclusion_folder]) == exclusion_folder:
            continue
        try:
            size = os.path.getsize(file_path)
        except Exception:
            continue
        key = (file, size)
        file_map[key].append(file_path)

# Move duplicates (preserve the first occurrence)
for key, paths in file_map.items():
    if len(paths) > 1:
        # Keep the first occurrence, move the rest
        original = paths[0]
        duplicates = paths[1:]
        for dup in duplicates:
            # Build destination path in temp folder
            dest = os.path.join(temp_folder, os.path.relpath(dup, scan_folder))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            try:
                shutil.move(dup, dest)
                print(f"Moved duplicate: {dup} -> {dest}")
            except Exception as e:
                print(f"Failed to move {dup}: {e}")

print("Duplicate removal complete.")

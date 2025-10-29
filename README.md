# Remove Dups

A modern Python web app to scan a folder (including OneDrive) for duplicate files, preserving the original and moving duplicates to a folder of your choice. Supports advanced criteria, exclusion folders, and file type targeting (pictures, video, audio, or all files). No files are deleted automatically—review and delete or restore as needed.

## Quick Start

1. **Double-click `start_remove_dups.bat`** (recommended)
   - This will automatically create a virtual environment, install all required dependencies, and start the app.
   - The app will open in your browser at [http://127.0.0.1:5003/](http://127.0.0.1:5003/)

2. **Manual setup (optional):**
   ```
   python -m venv venv
   venv\Scripts\activate
   python -m pip install --upgrade pip
   python -m pip install flask
   python rundupapp.py
   ```

## Features
- Web-based UI (Flask)
- Scan by name, size, and/or date
- Choose to scan only Pictures, Video, Audio, Files, or All Types
- Exclude specific folders from scanning
- Duplicates are **moved** (not deleted) to a folder you choose
- Results show what was kept, what was moved, and total bytes affected
- Designed for use with OneDrive, but works with any folder

## Usage

1. **Start the app:**
   ```
   python rundupapp.py
   ```
2. **Open your browser** and go to [http://127.0.0.1:5003/](http://127.0.0.1:5003/)
3. **Fill out the form:**
   - Enter the full path to the folder you want to scan (e.g., `C:\Users\YourName\OneDrive\Pictures`)
   - Optionally, enter exclusion folders (comma separated)
   - Choose a folder to move duplicates to (e.g., `C:\FilesTemp`)
   - Select scan type (Pictures, Video, Audio, Files, or All Types)
   - Select matching criteria (Name, Size, Date Modified)
4. **Click Run**
5. **Review results:**
   - The app will show which files were kept, which were moved, and the total bytes moved
   - Duplicates are moved to your chosen folder for review
   - You can restore or delete them as needed

## Notes
- The app never deletes files automatically.
- For large OneDrive folders, allow time for OneDrive to sync changes after running the tool.
- If you want to undo, move files back to their original locations.
- If you want to delete, remove them from the Move to folder.

## Requirements
- Python 3.7+
- Flask (auto-installed by the batch file)

Install dependencies:
```
pip install flask
```

---

&copy; 2025 Drake Svc LLC. All rights reserved.

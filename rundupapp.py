from flask import Flask, render_template, request, redirect, url_for, flash
import os
import shutil
from collections import defaultdict

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with a secure key in production

def remove_duplicates(scan_folder, exclusion_folders, temp_folder, criteria, scan_type, omit_system):
    # System/program folders to omit
    system_dirs = [
        os.environ.get('SystemRoot', r'C:\Windows'),
        r'C:\Program Files',
        r'C:\Program Files (x86)',
        os.path.expandvars(r'%APPDATA%'),
        os.path.expandvars(r'%LOCALAPPDATA%'),
        os.path.expandvars(r'%PROGRAMDATA%'),
        r'C:\Windows\System32',
    ]
    results = []
    total_bytes = 0
    os.makedirs(temp_folder, exist_ok=True)
    file_map = defaultdict(list)
    # Normalize exclusion folders
    exclusion_folders = [os.path.abspath(f.strip()) for f in exclusion_folders if f.strip()]
    image_exts = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.heic', '.raw'}
    video_exts = {'.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm', '.m4v', '.mpg', '.mpeg'}
    audio_exts = {'.mp3', '.wav', '.aac', '.flac', '.ogg', '.m4a', '.wma', '.aiff', '.opus'}
    for root, dirs, files in os.walk(scan_folder):
        for file in files:
            file_path = os.path.abspath(os.path.join(root, file))
            ext = os.path.splitext(file)[1].lower()
            # Skip files in any exclusion folder
            if any(os.path.commonpath([file_path, excl]) == excl for excl in exclusion_folders):
                continue
            # Omit system/program files if requested
            if omit_system:
                for sysdir in system_dirs:
                    if sysdir and os.path.commonpath([file_path, sysdir]) == sysdir:
                        continue
                # Also skip hidden/system files (Windows)
                try:
                    import ctypes
                    attrs = ctypes.windll.kernel32.GetFileAttributesW(file_path)
                    if attrs != -1 and (attrs & 2 or attrs & 4):  # FILE_ATTRIBUTE_HIDDEN or SYSTEM
                        continue
                except Exception:
                    pass
            # Filter by scan_type
            if scan_type == 'pictures' and ext not in image_exts:
                continue
            if scan_type == 'video' and ext not in video_exts:
                continue
            if scan_type == 'audio' and ext not in audio_exts:
                continue
            if scan_type == 'files' and (ext in image_exts or ext in video_exts or ext in audio_exts):
                continue
            # 'all' means no filtering
            try:
                size = os.path.getsize(file_path)
                mtime = os.path.getmtime(file_path)
            except Exception:
                continue
            key = []
            if 'name' in criteria:
                key.append(file)
            if 'size' in criteria:
                key.append(size)
            if 'date' in criteria:
                key.append(mtime)
            file_map[tuple(key)].append(file_path)
    for key, paths in file_map.items():
        if len(paths) > 1:
            original = paths[0]
            group = {
                'kept': original,
                'moved': [],
                'bytes': 0
            }
            duplicates = paths[1:]
            for dup in duplicates:
                dest = os.path.join(temp_folder, os.path.relpath(dup, scan_folder))
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                try:
                    size = os.path.getsize(dup)
                    shutil.move(dup, dest)
                    group['moved'].append({'src': dup, 'dest': dest, 'bytes': size})
                    group['bytes'] += size
                    total_bytes += size
                except Exception as e:
                    group['moved'].append({'src': dup, 'dest': f"Failed: {e}", 'bytes': 0})
            results.append(group)
    return results, total_bytes

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        scan_folder = request.form['scan_folder']
        exclusion_folders = request.form.get('exclusion_folders', '')
        move_to_folder = request.form.get('move_to_folder') or r'C:\FilesTemp'
        criteria = request.form.getlist('criteria')
        # Parse exclusion folders (comma separated)
        exclusion_folders = [f.strip() for f in exclusion_folders.split(',') if f.strip()]
        scan_type = request.form.get('scan_type', 'files')
        omit_system = bool(request.form.get('omit_system'))
        if not os.path.isdir(scan_folder):
            flash('Scan folder does not exist.', 'error')
            return redirect(url_for('index'))
        for excl in exclusion_folders:
            if not os.path.isdir(excl):
                flash(f'Exclusion folder does not exist: {excl}', 'error')
                return redirect(url_for('index'))
        if not os.path.isdir(move_to_folder):
            try:
                os.makedirs(move_to_folder, exist_ok=True)
            except Exception as e:
                flash(f'Could not create move-to folder: {move_to_folder} ({e})', 'error')
                return redirect(url_for('index'))
        results, total_bytes = remove_duplicates(scan_folder, exclusion_folders, move_to_folder, criteria, scan_type, omit_system)
        return render_template('result.html', results=results, total_bytes=total_bytes, move_to_folder=move_to_folder)
    return render_template('index.html')

import socket
import webbrowser
import threading
import time

def find_free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('', 0))
    port = s.getsockname()[1]
    s.close()
    return port

def open_browser_later(url):
    # Wait a moment to ensure the server is up
    time.sleep(1.5)
    try:
        webbrowser.open(url)
    except Exception as e:
        print(f"webbrowser.open failed: {e}. Trying PowerShell fallback...")
        try:
            import subprocess
            subprocess.Popen([
                'powershell', '-Command', f'start {url}'
            ])
        except Exception as e2:
            print(f"PowerShell fallback failed: {e2}")

if __name__ == '__main__':
    print("[Remove Dups] Starting up...", flush=True)
    print("Open your browser and go to http://127.0.0.1:5003/", flush=True)
    app.run(debug=True, port=5003)

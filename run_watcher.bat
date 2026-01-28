@echo off
echo Starting Enhanced File System Watcher...
echo Press Ctrl+C to stop the watcher.
python enhanced_watcher.py --watched-folder ./watched_files --verbose
pause
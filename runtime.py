"""Local platform integrations. No system-wide installs or PATH edits."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

def open_folder(path):
    if sys.platform == 'win32':
        os.startfile(str(path))
    else:
        command = 'open' if sys.platform == 'darwin' else 'xdg-open'
        subprocess.Popen([command, str(path)])

def setup_ffmpeg():
    """Expose the bundled executable to both FFmpeg commands and yt-dlp."""
    existing = shutil.which('ffmpeg')
    if existing and sys.prefix == sys.base_prefix:
        return existing
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        source = Path(get_ffmpeg_exe())
    except (ImportError, RuntimeError):
        if existing:
            return existing
        raise RuntimeError('FFmpeg belum tersedia. Jalankan pemasang MotionShelf.')
    if not source.is_absolute():
        return shutil.which(str(source)) or str(source)
    directory = Path(__file__).resolve().parent / '.runtime'
    directory.mkdir(exist_ok=True)
    binary = directory / ('ffmpeg.exe' if os.name == 'nt' else 'ffmpeg')
    if not binary.is_file() or binary.stat().st_size != source.stat().st_size:
        temp = binary.with_suffix('.tmp')
        shutil.copy2(source, temp)
        temp.chmod(0o755)
        temp.replace(binary)
    os.environ['PATH'] = str(directory) + os.pathsep + os.environ.get('PATH', '')
    return str(binary)

"""Run with the project's Python 3.12 virtual environment."""
import sys
import subprocess
import tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

def preview(record):
    from models import HERE
    from sources import download
    key, user, post, timestamp = record
    root=HERE/'examples'
    root.mkdir(exist_ok=True)
    dest=root/(key+'.mp4')
    image=root/(key+'.jpg')
    if image.is_file() and dest.is_file():return
    try:
        with tempfile.TemporaryDirectory(dir=root) as temp:
            folder=Path(temp)
            video,_=download(f'https://www.tiktok.com/@{user}/video/{post}',folder)
            settings=['ffmpeg','-nostdin','-v','error','-i',str(video),'-map','0:v:0','-an','-map_metadata','-1']
            subprocess.run(settings+['-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',
                    '-movflags','+faststart',str(folder/'preview.mp4')],check=True,timeout=90)
            subprocess.run(settings+['-ss',str(timestamp),'-frames:v','1','-q:v','2',str(folder/'poster.jpg')],check=True,timeout=30)
            (folder/'preview.mp4').replace(dest)
            (folder/'poster.jpg').replace(image)
    except Exception:
        print('Pratinjau lokal tidak tersedia untuk',key,'— gunakan tautan sumber.')

if __name__=='__main__':
    from models import HERE
    from runtime import setup_ffmpeg
    subprocess.run([sys.executable,str(HERE/'models.py')],check=True)
    subprocess.run([setup_ffmpeg(),'-version'],stdout=subprocess.DEVNULL,check=True)
    import curate, vision
    if '--no-previews' not in sys.argv:
        print('Menyiapkan empat pratinjau TikTok tanpa suara…',flush=True)
        jobs=zip(curate.REFERENCES,('stepan.straufvfx','__mcvisuals__','beingmayy','geryindrajaya'),curate.IDS,(3.6,4.05,44.15,9.6))
        with ThreadPoolExecutor(2) as pool:list(pool.map(preview,jobs))
    print('MotionShelf siap.')

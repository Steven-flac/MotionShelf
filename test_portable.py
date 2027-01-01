"""Run with python -m unittest -v from the repository, after setup."""
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import av
import cv2
import numpy as np
import requests

import curate
import runtime
import sources
import vision


class PortableTest(unittest.TestCase):
    def test_folder_actions(self):
        with patch.object(sys, 'platform', 'darwin'), patch('subprocess.Popen') as opening:
            runtime.open_folder(Path('Motion Shelf'))
            opening.assert_called_once_with(['open', 'Motion Shelf'])
        with patch.object(sys, 'platform', 'win32'), patch.object(os,'startfile',create=True) as opening:
            runtime.open_folder(Path('Motion Shelf'))
            opening.assert_called_once_with('Motion Shelf')

    def test_index(self):
        self.assertTrue(curate.instructional('Tutorial After Effects'))
        self.assertTrue(curate.instructional('Cara membuat animasi'))
        self.assertFalse(curate.instructional('Product motion showcase'))
        self.assertEqual(sources.intent('referensi motion bunga')[-1],'flower')
        for name in curate.REFERENCES:
            x=curate.PROFILE[name]
            self.assertTrue(curate.select(x,np.arange(len(x)),[(0,len(x))]),name)
        x=curate.PROFILE['editing']
        self.assertFalse(curate.select(x,np.arange(len(x)),[(0,len(x))]))

    def test_engine(self):
        runtime.setup_ffmpeg()
        model=vision.Clip()
        with tempfile.TemporaryDirectory(prefix='Motion Shelf ') as folder:
            root=Path(folder)
            path=root/'demo.mp4'
            writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),24,(320,180))
            self.assertTrue(writer.isOpened())
            for i in range(48):
                frame=np.full((180,320,3),20 if i<24 else 235,np.uint8)
                color=(255,245,202) if i<24 else (10,30,30)
                cv2.putText(frame,'Studio',(30+i,112),cv2.FONT_HERSHEY_DUPLEX,1.6,color,2)
                writer.write(frame)
            writer.release()
            import threading
            event=threading.Event()
            times,frames,moves,spans=vision.sample(path,event)
            self.assertEqual(len(spans),2)
            features=model.embed(frames)
            self.assertEqual(features.shape,(len(frames),512))
            rows=vision.rank(times,features,moves,spans,model.prompts('tipografi',''))
            self.assertTrue(all(np.isfinite(r['score']) for r in rows))
            vision.render(path,root,rows,event)
            for i in range(2):
                self.assertTrue(curate.has_detail(root/f'{i:03d}.jpg'))
                with av.open(str(root/f'{i:03d}.mp4')) as media:
                    self.assertEqual(len(media.streams.video),1)
                    self.assertEqual(len(media.streams.audio),0)

    def test_launch(self):
        with socket.socket() as s:
            s.bind(('127.0.0.1',0))
            port=s.getsockname()[1]
        url=f'http://127.0.0.1:{port}'
        launch=['cmd.exe','/d','/c','Launch.cmd'] if os.name=='nt' else ['./Launch.command']
        with tempfile.TemporaryDirectory(prefix='Library ') as folder:
            proc=subprocess.Popen(launch+['--no-browser','--port',str(port)],
                env={**os.environ,'MOTIONSHELF_LIBRARY':folder,'CI':'true'})
            try:
                for _ in range(100):
                    if proc.poll() is not None:self.fail('Launcher exited early')
                    try:
                        r=requests.get(url+'/state',timeout=3)
                        break
                    except requests.ConnectionError:time.sleep(.3)
                else:self.fail('Server failed to start')
                state=r.json()
                self.assertTrue(state['ready'])
                self.assertFalse(state['jobs'])
                self.assertIn('MotionShelf',requests.get(url,timeout=5).text)
                self.assertEqual(requests.post(url+'/shutdown',timeout=5).status_code,403)
                stop=requests.post(url+'/shutdown',headers={'X-Motion':state['token']},json={},timeout=5)
                self.assertEqual(stop.status_code,200)
                self.assertEqual(proc.wait(timeout=12),0)
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=10)

if __name__=='__main__':
    unittest.main()

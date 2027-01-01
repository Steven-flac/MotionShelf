"""MotionShelf • local single-user reference library."""
import os, json, time, shutil, threading, secrets, re, argparse, traceback, webbrowser, mimetypes, hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, unquote
from pathlib import Path
import numpy as np
from models import HERE, ready
import sources, vision, curate, tempfile
from runtime import open_folder, setup_ffmpeg

DEFAULT_LIBRARY=HERE/('Koleksi' if (HERE/'Koleksi').is_dir() else 'Library')
ROOT=Path(os.getenv('MOTIONSHELF_LIBRARY',DEFAULT_LIBRARY)).resolve()
ROOT.mkdir(parents=True,exist_ok=True)
UPLOAD=ROOT/'imports'
UPLOAD.mkdir(exist_ok=True)
lock=threading.RLock()
cancel=threading.Event()
token=secrets.token_hex(24)
active=None
model=None
jobs={}
def save(path,data):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    tmp.replace(path)

LEGACY_LABELS={
    'Selesai':'Complete','Proses sebelumnya terputus':'Previous session interrupted',
    'Hasil terbatas. Coba variasi kata kunci atau impor video.':'Limited results. Try different keywords or import videos.',
    'Dihentikan · hasil yang sudah jadi tetap tersimpan':'Stopped. Completed clips are saved.',
    'Gerak cepat':'Fast motion','Gerak halus':'Subtle motion','Hampir diam':'Nearly still',
    'Bentuk muncul':'Shape emerging','Lokal':'Local','Video duplikat':'Duplicate video',
    'Video tidak tersedia atau format gagal dibaca':'Video unavailable or unreadable format',
    'Akses dibatasi atau perlu login':'Restricted access or sign-in required',
    'Video kosong atau melebihi batas':'Video is empty or exceeds the limit',
    'Waktu koneksi habis':'Connection timed out','Platform menolak unduhan':'Download blocked by the platform',
    'Platform membatasi permintaan':'Platform rate limit reached',
}
for file in sorted([*ROOT.glob('*/hasil.json'),*ROOT.glob('*/results.json')]):
    job=json.loads(file.read_text(encoding='utf8'))
    if job['state']=='running':
        job.update(state='stopped',message='Previous session interrupted')
        save(file,job)
    # Only filter the in-memory view. Existing video files and manifests stay intact.
    job['clips']=curate.filter_clips(ROOT,job['clips'])
    job['message']=LEGACY_LABELS.get(job['message'],job['message'])
    for row in job['clips']+job['errors']:
        for key in ('platform','tag','message'):
            if row.get(key) in LEGACY_LABELS:row[key]=LEGACY_LABELS[row[key]]
    job['hidden']=max(0,job['done']-len({c['video'] for c in job['clips']}))+job.get('excluded',0)
    jobs[job['id']]=job

def update(j,**changes):
    with lock:
        j.update(changes)
        save(ROOT/j['id']/'results.json',j)

def get_model():
    global model
    if model is None:model=vision.Clip()
    return model

def worker(j,inputs):
    global active
    folder=ROOT/j['id']
    seen=set()
    try:
        m=get_model()
        prompt=m.prompts(j['query'],j['focus'])
        if j['kind']=='search':
            update(j,message='Finding public videos…')
            inputs=sources.discover(j['query'],j['focus'],j['platforms'],j['target'],cancel)
        for platform,value in inputs:
            if cancel.is_set():raise InterruptedError
            if shutil.disk_usage(folder).free<1024**3:raise ValueError('Less than 1 GB of free space remains.')
            n=j['attempts']+1
            url=''
            staging=None
            try:
                if platform in sources.DOMAINS:
                    url=value
                    update(j,attempts=n,message=f'Downloading from {platform} · candidate {n}')
                    staging=tempfile.TemporaryDirectory(dir=folder)
                    path,title=sources.download(value,Path(staging.name))
                else:
                    update(j,attempts=n,message='Preparing local video…')
                    original,title=value
                    path=folder/(f'video-{n:03d}'+original.suffix)
                    original.replace(path)
                    if curate.instructional(title):raise sources.Filtered()
                with path.open('rb') as f: digest=hashlib.file_digest(f,'sha256').digest()
                if digest in seen:
                    path.unlink()
                    raise ValueError('Duplicate video')
                seen.add(digest)
                update(j,downloaded=j['downloaded']+1,message=f'Detecting scenes · video {n}')
                out=folder/path.stem
                def progress(frac):
                    with lock:j.update(message=f'Analyzing visuals · video {n} · {frac:.0%}' if frac<1 else f'Saving clips · video {n}')
                rows=vision.analyse(path,out,m,prompt,cancel,progress)
                if rows and staging:path.replace(folder/path.name)
                for r in rows:
                    i=r['number']-1
                    r.update(title=title,platform=platform,url=url,src=f"/media/{j['id']}/{out.name}/{i:03d}",video=n)
                update(j,clips=j['clips']+rows,done=j['done']+1,hidden=j['hidden']+int(not rows))
            except sources.Filtered:
                update(j,excluded=j['excluded']+1,hidden=j['hidden']+1)
            except InterruptedError:raise
            except Exception as e:
                traceback.print_exc()
                msg=str(e)[:110] if isinstance(e,ValueError) else 'Could not process this video.'
                update(j,errors=j['errors']+[dict(platform=platform,url=url,message=msg)])
            finally:
                if staging:staging.cleanup()
            if j['done']>=j['target']:break
            if j['kind']=='search':update(j,message='Looking for more videos…')
        if cancel.is_set():raise InterruptedError
        msg='Complete' if j['done']>=j['target'] else 'Limited results. Try different keywords or import videos.'
        update(j,state='finished',message=msg)
    except InterruptedError:
        update(j,state='stopped',message='Stopped. Completed clips are saved.')
    except Exception as e:
        traceback.print_exc()
        update(j,state='error',message=str(e)[:160])
    finally:
        with lock:active=None

def start(data):
    global active
    if active:raise ValueError('Wait for the current session to finish or stop it first.')
    if not ready():raise ValueError('Models are missing. Run Setup again.')
    kind=data['kind']
    query=data['query'].strip()[:200]
    if not query:raise ValueError('Enter a search term.')
    focus=data.get('focus','').strip()[:100]
    inputs=[]
    platforms=list(dict.fromkeys(p for p in data.get('platforms',[]) if p in sources.DOMAINS))
    if kind=='search':
        if not platforms:raise ValueError('Select at least one platform.')
        target=max(1,min(50,int(data['target'])))
    elif kind=='import':
        for item in data.get('files',[]):
            fid=item['id']
            if not re.fullmatch(r'[0-9a-f]{24}\.(?:mp4|mov|mkv|webm|m4v)',fid) or not (UPLOAD/fid).is_file():raise ValueError('File not found')
            inputs.append(('Local',(UPLOAD/fid,item['title'][:100])))
        for raw in data.get('links','').split():
            record=sources.canonical(raw)
            if not record:raise ValueError('Use a direct HTTPS link to a TikTok video or Instagram Reel.')
            if record not in inputs:inputs.append(record)
        if not 1<=len(inputs)<=50:raise ValueError('Choose between 1 and 50 videos.')
        target=len(inputs)
    else:raise ValueError('Unknown mode')
    jid=time.strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(3)
    (ROOT/jid).mkdir()
    job=dict(id=jid,created=time.time(),kind=kind,query=query,focus=focus,topic=sources.intent(query,focus)[1],platforms=platforms,target=target,
             state='running',message='Loading local AI…',attempts=0,downloaded=0,done=0,hidden=0,excluded=0,clips=[],errors=[])
    update(job)
    jobs[jid]=job
    active=jid
    cancel.clear()
    threading.Thread(target=worker,args=(job,inputs),daemon=True).start()
    return jid

def search_library(q):
    # Reuse saved image embeddings instead of decoding all the videos again.
    with lock:
        old=[j['clips'][:] for j in jobs.values()]
        prompt=get_model().prompts(q,'')
    ranked=[]
    for clips in old:
        for base in dict.fromkeys(c['src'].rsplit('/',1)[0] for c in clips):
            path=ROOT/base.removeprefix('/media/')/'index.npz'
            if not path.exists():continue
            with np.load(path) as idx:
                rows=vision.rank(idx['times'],idx['features'],idx['motion'],idx['spans'],prompt)
            group=[c for c in clips if c['src'].rsplit('/',1)[0]==base]
            for c in group:
                r=rows[c['number']-1]
                ranked.append({**c,**r,'score':round(r['score']+c.get('styleBoost',0),5)})
    return sorted(ranked,key=lambda x:-x['score'])

def summary(j):
    return {k:v for k,v in j.items() if k not in ('clips','errors')}|{'count':len(j['clips'])}

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def finish_headers(self):
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'")
        self.end_headers()
    def reply(self,obj,status=200):
        body=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.finish_headers()
        self.wfile.write(body)
    def valid(self):
        return self.headers.get('Host') in [f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}']
    def do_GET(self):
        if not self.valid():return self.send_error(403)
        name=unquote(urlsplit(self.path).path)
        with lock:
            if name=='/state':
                previews=[key for key in curate.REFERENCES if all((HERE/'examples'/f'{key}.{ext}').is_file() for ext in ('jpg','mp4'))]
                return self.reply(dict(token=token,ready=ready(),active=active,previews=previews,jobs=[summary(j) for j in reversed(jobs.values())],root=str(ROOT)))
            if name.startswith('/job/') and name[5:] in jobs:return self.reply(jobs[name[5:]])
            if name=='/all':return self.reply([c for j in reversed(jobs.values()) for c in j['clips']])
        if name in ('/','/app.js','/style.css','/favicon.svg'):
            path=HERE/'web'/('index.html' if name=='/' else name[1:])
        elif re.fullmatch(r'/examples/[a-z]+\.(?:mp4|jpg)',name):
            path=HERE/name[1:]
        elif re.fullmatch(r'/media/[\da-f-]+/[\w-]+/\d+\.(?:mp4|jpg)',name):
            path=ROOT/name[7:]
        else:return self.send_error(404)
        if not path.is_file():return self.send_error(404)
        size=path.stat().st_size
        rng=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
        a,b=(int(rng[1]),min(size-1,int(rng[2] or size-1))) if rng else (0,size-1)
        if not 0<=a<=b<size:return self.send_error(416)
        self.send_response(206 if rng else 200)
        if rng:self.send_header('Content-Range',f'bytes {a}-{b}/{size}')
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Content-Type', {'.js':'text/javascript','.css':'text/css','.mp4':'video/mp4','.svg':'image/svg+xml'}.get(path.suffix,mimetypes.guess_type(str(path))[0]))
        self.send_header('Content-Length',str(b-a+1))
        self.finish_headers()
        try:
            with path.open('rb') as f:
                f.seek(a)
                while a<=b:
                    block=f.read(min(1048576,b-a+1))
                    if not block:break
                    self.wfile.write(block);a+=len(block)
        except (ConnectionResetError,BrokenPipeError,ConnectionAbortedError):pass

    def do_POST(self):
        if not self.valid() or self.headers.get('X-Motion')!=token:return self.send_error(403)
        try:
            size=int(self.headers.get('Content-Length',0))
            if self.path=='/upload':
                ext=self.headers.get('X-Ext','').lower()
                if ext not in ['mp4','mov','mkv','webm','m4v'] or not 0<size<=300*1024**2:raise ValueError('Unsupported video format or file larger than 300 MB.')
                if shutil.disk_usage(ROOT).free<size+1024**3:raise ValueError('Not enough disk space.')
                fid=secrets.token_hex(12)+'.'+ext
                with (UPLOAD/fid).open('wb') as f:
                    while size:
                        buf=self.rfile.read(min(size,1048576))
                        if not buf:raise ValueError('Upload interrupted')
                        f.write(buf);size-=len(buf)
                return self.reply({'id':fid})
            if size>100000:return self.send_error(413)
            data=json.loads(self.rfile.read(size))
            if self.path=='/rank':return self.reply(search_library(data['query'][:200]))
            with lock:
                if self.path=='/start':return self.reply({'id':start(data)})
                if self.path=='/shutdown':
                    if active:raise ValueError('Wait for the session to finish or stop it first.')
                    self.reply({})
                    threading.Thread(target=self.server.shutdown,daemon=True).start()
                    return
                if self.path=='/cancel' and active==data['id']:cancel.set();return self.reply({})
                if self.path=='/folder':
                    open_folder(ROOT/data['id'] if data.get('id') in jobs else ROOT)
                    return self.reply({})
            self.send_error(404)
        except Exception as ex:self.reply({'error':str(ex)[:200]},400)

if __name__=='__main__':
    setup_ffmpeg()
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=8765)
    p.add_argument('--no-browser',action='store_true')
    args=p.parse_args()
    address=f'http://127.0.0.1:{args.port}'
    try:httpd=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    except OSError:
        if not args.no_browser:webbrowser.open(address)
        raise SystemExit('The port is already in use. Check for another running instance.')
    print('MotionShelf  |  '+address+'\nKeep this window open. Press Ctrl+C to quit.',flush=True)
    if not args.no_browser:webbrowser.open(address)
    try:httpd.serve_forever()
    except KeyboardInterrupt:cancel.set()

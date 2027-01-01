"""Public video discovery and silent video downloads. No account/profile access."""
import json, os, re, sys, subprocess, time, hashlib
from pathlib import Path
from urllib.parse import urlsplit, unquote
from itertools import zip_longest
from concurrent.futures import ThreadPoolExecutor
import requests
import av

sys.path.append(str(Path(__file__).resolve().parent/'vendor'))
from ddgs import DDGS
from curate import instructional, is_reference

class Filtered(ValueError):
    """Excluded before scene analysis."""

DOMAINS = {'TikTok':'tiktok.com', 'Instagram':'instagram.com/reel/'}
STOP = r'\b(?:aku|saya|ingin|tolong|mau|gw|gue|carikan|cari|referensi|inspirasi|contoh|yang|untuk|dengan|berbentuk|membentuk|seperti|reference|ideas?|video|of|a|the|my|find)\b'
DESIGN = r'\b(?:motion|graphics?|grafis|grafik|desain|design|animation|animated|animasi|ai|2d|3d|gerakan|gerak|efek|transition|transisi|effect|morphing|art|edit|editing|visual|vfx|style)\b'
VOCAB = {'bunga':'flower','mekar':'blooming','kelopak':'petals','mawar':'rose','pohon':'tree','kupu-kupu':'butterfly','daun':'leaf','air':'water','hujan':'rain','api':'fire','asap':'smoke','huruf':'letters','tipografi':'typography','kinetik':'kinetic','cahaya':'light','mata':'eye','langit':'sky','laut':'ocean','kaca':'glass','kertas':'paper','bola':'ball','warna':'color','cair':'liquid','abstrak':'abstract','berputar':'rotating','awan':'cloud','mobil':'car','sepatu':'shoes','pecah':'shatter','melayang':'floating','partikel':'particles','emas':'gold','hati':'heart','gelombang':'wave','berubah':'morph'}
def clean(s,pattern=STOP):
    return ' '.join(re.sub(pattern,' ',s,flags=re.I).strip(' ,.-').split())

def intent(query,focus=''):
    main = clean(query) or query.strip()
    topic = focus.strip() or clean(main,DESIGN)
    if topic and not re.search(r'\w',topic):
        topic=''
    english = ' '.join(VOCAB.get(w.lower(),w) for w in topic.split())
    return main, topic, english

def canonical(raw):
    try:
        u=urlsplit(unquote(raw.strip()))
        if u.scheme!='https' or u.username or u.port: return
        if u.hostname in ('www.tiktok.com','m.tiktok.com','tiktok.com'):
            m=re.fullmatch(r'/(@[\w.-]+)/video/(\d{10,24})/?',u.path)
            if m: return 'TikTok','https://www.tiktok.com/'+m[1]+'/video/'+m[2]
            if re.fullmatch(r'/t/[a-zA-Z0-9_-]+/?',u.path):return 'TikTok','https://www.tiktok.com'+u.path
        if u.hostname in ('vt.tiktok.com','vm.tiktok.com') and re.fullmatch(r'/[\w-]+/?',u.path):
            return 'TikTok','https://'+u.hostname+u.path
        if u.hostname in ('www.instagram.com','instagram.com','m.instagram.com'):
            m=re.fullmatch(r'/(?:[\w.]+/)?(reels?|p)/([\w-]{5,30})/?',u.path)
            if m:return 'Instagram','https://www.instagram.com/'+('p' if m[1]=='p' else 'reel')+'/'+m[2]+'/'
    except ValueError:
        return

def query_page(platform, phrase, page):
    q=f"site:{DOMAINS[platform]} {phrase}"
    try:
        if os.getenv('SERPER_API_KEY'):
            response=requests.post('https://google.serper.dev/search',json={'q':q,'page':page},headers={'X-API-KEY':os.environ['SERPER_API_KEY']},timeout=12)
            response.raise_for_status()
            rows=response.json()['organic']
        else:
            rows=DDGS(timeout=7).text(q,backend='duckduckgo,yahoo,startpage',max_results=25,page=page)
        urls=[]
        for row in rows:
            item=canonical(row.get('href') or row.get('link',''))
            snippet=' '.join(str(row.get(k,'')) for k in ('title','body','snippet'))
            if item and (is_reference(item[1]) or not instructional(snippet)):
                urls.append(item)
        return list(dict.fromkeys(r for r in urls if r and r[0]==platform))
    except Exception:
        return []

def discover(query,focus,platforms,target,cancel):
    main,subject,en=intent(query,focus)
    base=en or main
    variants=list(dict.fromkeys([
        base+' motion design showcase',main+' -tutorial',
        base+' kinetic typography brand animation',base+' product motion graphics',
        base+' UI motion design',main+' animation reel',base+' logo animation',main]))
    seen=set()
    with ThreadPoolExecutor(2) as pool:
        for index in range(8 if target<=10 else 16):
            if cancel.is_set():return
            term=variants[index%len(variants)]
            page=1+index//len(variants)
            batches=list(pool.map(lambda platform:query_page(platform,term,page),platforms))
            for group in zip_longest(*batches):
                for item in group:
                    if item and item[1] not in seen:
                        seen.add(item[1])
                        yield item
            if len(seen)>=max(target*2,8) or cancel.wait(1.2):return

def command(args,timeout):
    try:
        proc=subprocess.run(args,capture_output=True,timeout=timeout,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except subprocess.TimeoutExpired:
        raise ValueError('Connection timed out')
    if proc.returncode:
        msg=proc.stderr.decode('utf8','replace').lower()
        if 'login' in msg or 'sign in' in msg or 'private' in msg or 'log in' in msg:
            raise ValueError('Restricted access or sign-in required')
        if '429' in msg or 'rate limit' in msg:raise ValueError('Platform rate limit reached')
        if '403' in msg:raise ValueError('Download blocked by the platform')
        raise ValueError('Video unavailable or unreadable format')
    return proc.stdout

def download(url, folder):
    if not canonical(url):raise ValueError('Unsupported link')
    dest=folder/(hashlib.sha256(url.encode()).hexdigest()[:16]+'.mp4')
    args=[sys.executable,'-X','utf8','-m','yt_dlp','--ignore-config','--no-playlist','--no-warnings',
          '--socket-timeout','12','--retries','1','--extractor-retries','1','--no-progress',
          '--no-simulate','--print','after_move:%(.{uploader,channel,title,description})j','--encoding','utf-8',
          '--match-filters','duration <=? 300','--max-filesize','200M','--no-continue',
          '--downloader','ffmpeg','--downloader-args','ffmpeg_o:-an -sn -dn -map_metadata -1 -t 300 -fs 209715200',
          '-f','bestvideo[protocol=https][height<=1080]/best[protocol=https][height<=1080][vcodec^=h264]/best[protocol=https][height<=1080]/best[protocol=https]',
          '-o',str(dest),url]
    try:
        raw=command(args,150)
        if not dest.exists() or dest.stat().st_size<1000:raise ValueError('Video is empty or exceeds the limit')
        with av.open(str(dest), options={'protocol_whitelist':'file'}) as media:
            if not media.streams.video or media.streams.audio:
                raise ValueError('Could not isolate the video track')
    except Exception:
        dest.unlink(missing_ok=True)
        dest.with_suffix('.mp4.part').unlink(missing_ok=True)
        raise
    metadata=json.loads(raw.decode('utf8','replace').strip().splitlines()[-1])
    label=metadata.get('uploader') or metadata.get('channel') or metadata.get('title') or 'Video'
    if not is_reference(url) and instructional(' '.join(str(v or '') for v in metadata.values())):
        raise Filtered('Instructional content')
    return dest,label[:85]

"""Compare video embeddings against finished product reels and editing walkthroughs."""
import re
import cv2
import numpy as np
from models import MODELS

REFERENCES=('gemini','opal','apple','gojek')
IDS=('7717725885213871383','7688729748096290080','7661728180885097749','7723238658224049460')
with np.load(MODELS/'style.npz',allow_pickle=False) as data:
    PROFILE={key:data[key].astype(np.float32) for key in data.files}

# Some creators use hashtags without spaces, e.g. #capcuttutorial.
INSTRUCTIONS=re.compile(
    r'tutorial|tutoria[lł]|(?:^|\W)(?:tuts?|how\s*to|step[\s-]*by[\s-]*step|'
    r'editing\s+tips|learn\s+(?:to|how|after effects|motion)|behind the scenes|'
    r'breakdown|walkthrough|making of|cara\s+(?:membuat|bikin|edit|buat|mengedit)|'
    r'belajar\s+(?:edit|motion|after effects)|trik\s+edit|tips\s+edit|green\s*screen|'
    r'free\s+(?:preset|template|project)|preset\s+(?:download|gratis)|download\s+template)'
    r'\b|(?:ae|capcut|edit|motion|am)tuts?\d*\b',re.I)

def is_reference(url):
    return url.rstrip('/').rsplit('/',1)[-1] in IDS

def instructional(text):
    return bool(INSTRUCTIONS.search(text or ''))

def select(features,times,spans,omit=None):
    """Reject whole tutorials before considering individual shots.

    omit is used in tests to score each reference without using its own frames.
    The returned keys are original zero-based scene indices, never renumbered.
    """
    if len(features)==0:return {}
    x=features.astype(np.float32,copy=False)
    pos=np.stack([(x@PROFILE[k].T).max(axis=1) for k in REFERENCES if k!=omit])
    affinity=pos.max(0)
    editor=(x@PROFILE['editing'].T).max(1)
    other=(x@PROFILE['other'].T).max(1)
    design=(x@PROFILE['wanted'].T).max(1)
    text=design-(x@PROFILE['unwanted'].T).max(1)
    margin=affinity-np.maximum(editor,other)
    tutorial=(editor>affinity+.031)|((editor>.74)&(text<-.042))
    fits=(affinity>=.674)&(margin>=-.025)&(text>=-.029)&~tutorial
    # A short finished intro must not rescue a longer editing walkthrough.
    if tutorial.mean()>.19 or fits.mean()<.58 or margin.mean()<-.012 or text.mean()<-.017:
        return {}
    result={}
    for i,(a,b) in enumerate(spans):
        ix=(times>=a)&(times<b)
        if not ix.any() or tutorial[ix].mean()>.08 or fits[ix].mean()<.65:continue
        if margin[ix].mean()<-.013 or text[ix].mean()<-.018 or design[ix].mean()<.252:continue
        # Use the profile as a ranking boost while retaining keyword relevance.
        boost=.19*(affinity[ix].mean()-.70)+.18*margin[ix].mean()
        result[i]=round(float(boost),5)
    return result

def has_detail(path):
    if not path.is_file():return False
    frame=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
    if frame is None:return False
    thumb=cv2.resize(frame,(320,180),interpolation=cv2.INTER_AREA)
    return np.count_nonzero(cv2.Canny(thumb,35,80))>=45

def filter_clips(root,clips):
    groups={}
    for c in clips:
        groups.setdefault(c['src'].rsplit('/',1)[0],[]).append(c)
    kept=[]
    for prefix,group in groups.items():
        head=group[0]
        if head['platform']=='Contoh':continue
        if not is_reference(head.get('url','')) and instructional(head['title']):continue
        path=root/prefix.removeprefix('/media/')/'index.npz'
        if not path.is_file():continue
        try:
            with np.load(path,allow_pickle=False) as data:
                approved=select(data['features'],data['times'],data['spans'])
        except (ValueError,OSError,KeyError):
            continue
        for c in group:
            index=c['number']-1
            if index in approved and has_detail(path.parent/f'{index:03d}.jpg'):
                bump=approved[index]
                kept.append({**c,'score':round(c['score']-c.get('styleBoost',0)+bump,5),'styleBoost':bump})
    return kept

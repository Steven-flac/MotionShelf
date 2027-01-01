"""Sample motion and cuts, embed frames and rank scenes by visual change."""
from pathlib import Path
import av, cv2, numpy as np, onnxruntime as ort
import tempfile
import curate
from safetensors.numpy import load_file
from tokenizers import Tokenizer
from models import MODELS
from sources import intent, command

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)

class Clip:
    def __init__(self):
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=5
        opts.inter_op_num_threads=1
        self.vision,self.text=[ort.InferenceSession(str(MODELS/name),opts,providers=['CPUExecutionProvider']) for name in ['vision.onnx','text.onnx']]
        self.tok=Tokenizer.from_file(str(MODELS/'tokenizer.json'))
        self.tok.enable_padding()
        self.tok.enable_truncation(max_length=96)
        self.weight=load_file(str(MODELS/'dense.safetensors'))['linear.weight']

    def encode(self,phrases):
        items=self.tok.encode_batch(phrases)
        mask=np.asarray([t.attention_mask for t in items],dtype=np.int64)
        hidden=self.text.run(None,{'input_ids':np.asarray([t.ids for t in items],dtype=np.int64),'attention_mask':mask})[0]
        pooled=(hidden*mask[:,:,None]).sum(1)/mask.sum(1)[:,None]
        return unit(pooled@self.weight.T)

    def prompts(self,q,focus):
        main,topic,en=intent(q,focus)
        texts=[topic or main, en or main,'a graphic illustration of '+(en or main),
               'motion graphics, '+(en or main)+' animation',
               'abstract motion design, digital vector graphics and shapes',
               'a person talking to the camera, a selfie',
               'a blank black screen']
        x=self.encode(texts)
        return np.stack([unit(x[:4].mean(0)),x[4],x[5],x[6]]),bool(topic)

    def embed(self,batch):
        x=np.asarray(batch,dtype=np.float32)/255.
        x=(x-np.array([.48145466,.4578275,.40821073],np.float32))/np.array([.26862954,.26130258,.27577711],np.float32)
        return unit(self.vision.run(None,{'pixel_values':x.transpose(0,3,1,2).copy()})[0])

def sample(path,cancel):
    frames=[]; times=[]; motion=[]; cuts=[0]; last=None; prev=None; start=None
    with av.open(str(path),options={'protocol_whitelist':'file'}) as media:
        video=media.streams.video[0]
        codec=video.cctx if hasattr(video,'cctx') else video.codec_context
        codec.thread_type='AUTO'
        fps=float(video.average_rate or 30)
        if codec.width*codec.height>16777216:raise ValueError('Resolusi melebihi 16 megapiksel')
        end=0
        for i,frame in enumerate(media.decode(video)):
            if cancel.is_set():raise InterruptedError
            t=frame.time if frame.time is not None else i/fps
            if start is None:start=t
            t-=start
            end=t+1/fps
            if t>300.25:raise ValueError('Panjang video melebihi 5 menit')
            if last is not None and t-last<.113:continue
            last=t
            rgb=frame.reformat(width=112,height=112,format='rgb24').to_ndarray()
            thumb=cv2.resize(rgb,(40,40),interpolation=cv2.INTER_AREA)
            hist=cv2.calcHist([thumb],[0,1,2],None,[6]*3,[0,256]*3)
            if prev is not None:
                delta=float(cv2.absdiff(prev,thumb).mean()/255)
                dist=cv2.compareHist(oldhist,hist,cv2.HISTCMP_BHATTACHARYYA)
                if t-cuts[-1]>=.62 and (delta>.34 or (delta>.125 and dist>.65)):
                    cuts.append(t)
                    delta=0
                motion.append((t,delta))
            if not times or t-times[-1]>=.31 or t==cuts[-1]:
                frames.append(frame.reformat(width=224,height=224,format='rgb24').to_ndarray())
                times.append(t)
            prev,oldhist=thumb,hist
    if not times or end<.22:raise ValueError('Video terlalu singkat atau rusak')
    if len(cuts)>1 and end-cuts[-1]<.42:cuts.pop()
    cuts.append(end)
    spans=[]
    for a,b in zip(cuts,cuts[1:]):
        # Keep long takes browsable, placing breaks where movement slows down.
        while b-a>8.5:
            candidates=[(v+.018*abs(t-a-6.5),t) for t,v in motion if a+5<t<min(a+8,b-1.2)]
            point=min(candidates)[1] if candidates else a+7
            spans.append((a,point)); a=point
        spans.append((a,b))
    return np.array(times),frames,motion,spans

def rank(times,features,motion,spans,prompt):
    vectors,specific=prompt
    sims=features@vectors.T
    results=[]
    for a,b in spans:
        ix=np.where((times>=a)&(times<b))[0]
        if not len(ix):ix=np.array([np.argmin(abs(times-(a+b)/2))])
        subject,design,person,blank=sims[ix].T
        moves=np.array([v for t,v in motion if a<t<b] or [0.])
        strength=min(1.,np.percentile(moves,75)/.075)
        quality=design-np.maximum(person,blank)
        peak=int(np.argmax(subject+.18*quality))
        # Compare first frames to a later visual match, rewarding motion leading into that moment.
        early=float(subject[:max(1,len(ix)//4)].mean())
        rise=max(0,float(subject[peak])-early)
        before=[v for t,v in motion if max(a,times[ix[peak]]-1.6)<t<=times[ix[peak]]+.1]
        forming=min(1.,rise/.055)*min(1.,np.mean(before)/.045) if before and peak>0 else 0.
        match=float(.68*subject[peak]+.32*subject.mean())
        score=match+.18*float(quality.mean())+.024*strength+(.047 if specific else .01)*forming
        results.append(dict(start=round(a,3),end=round(b,3),peak=round(float(times[ix[peak]]),3),
            score=round(float(score),5),similarity=round(match,5),motion=round(float(strength),3),
            rise=round(float(forming),3),
            curve=[[round(float(t-a),3),round(float(s),4)] for t,s in zip(times[ix],subject)],
            tag='Bentuk muncul' if specific and forming>.20 and match>.265 else
            'Gerak cepat' if strength>.73 else 'Gerak halus' if strength>.1 else 'Hampir diam'))
    return results

def render(source,out,rows,cancel):
    args=['ffmpeg','-nostdin','-v','error','-protocol_whitelist','file','-i',str(source),'-map','0:v:0',
        '-vf',"scale=w='min(iw,1280)':h='min(ih,1280)':force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1",
        '-an','-sn','-dn','-map_metadata','-1','-c:v','libx264','-threads','5','-preset','veryfast','-crf','19','-pix_fmt','yuv420p']
    if len(rows)>1:
        points=','.join(str(r['start']) for r in rows[1:])
        args+=['-force_key_frames',points,'-f','segment','-segment_times',points,'-segment_time_delta','0.02','-reset_timestamps','1','-segment_format_options','movflags=+faststart',str(out/'%03d.mp4')]
    else:args+=['-movflags','+faststart',str(out/'000.mp4')]
    command(args,600)
    for i,row in enumerate(rows):
        if cancel.is_set():raise InterruptedError
        video=out/f'{i:03d}.mp4'
        cap=cv2.VideoCapture(str(video))
        cap.set(cv2.CAP_PROP_POS_MSEC,max(0,row['peak']-row['start'])*1000)
        ok,image=cap.read()
        if not ok:
            cap.set(cv2.CAP_PROP_POS_FRAMES,0);ok,image=cap.read()
        cap.release()
        if not ok:raise ValueError('Ekspor adegan gagal')
        scale=min(1,840/max(image.shape[:2]))
        if scale<1:image=cv2.resize(image,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(video.with_suffix('.jpg')),image,[cv2.IMWRITE_JPEG_QUALITY,92])

def analyse(source,out,model,prompt,cancel,progress=lambda x:None):
    times,frames,moves,spans=sample(source,cancel)
    parts=[]
    for i in range(0,len(frames),12):
        if cancel.is_set():raise InterruptedError
        parts.append(model.embed(frames[i:i+12]))
        progress(min(i+12,len(frames))/len(frames))
    features=np.concatenate(parts)
    selected=curate.select(features,times,spans)
    if not selected:return []
    rows=rank(times,features,moves,spans,prompt)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage=Path(tmp)
        render(source,stage,rows,cancel)
        selected={k:v for k,v in selected.items() if curate.has_detail(stage/f'{k:03d}.jpg')}
        if not selected:return []
        out.mkdir(exist_ok=True)
        np.savez_compressed(out/'index.npz',times=times,features=features,motion=moves,spans=spans)
        for index,boost in selected.items():
            for ext in ('jpg','mp4'):
                name=f'{index:03d}.{ext}'
                (stage/name).replace(out/name)
            rows[index].update(number=index+1,styleBoost=boost,score=round(rows[index]['score']+boost,5))
    return [rows[i] for i in selected]

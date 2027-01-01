"""Download the ONNX weights into this app's folder, with integrity checks."""
from pathlib import Path
import hashlib
import requests
import concurrent.futures as futures

HERE = Path(__file__).resolve().parent
MODELS = HERE / 'models'
REVISIONS = {
    'Xenova/clip-vit-base-patch32':'6b7c523703ae26e39be4b03774966f8571c7f523',
    'sentence-transformers/clip-ViT-B-32-multilingual-v1':'58edf8cada9e398793dca955574a48cbb7f18be2',
}
CHECKSUMS = {
    'vision.onnx':'583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299',
    'text.onnx':'fbc8fbeaa5237d96bd1bf430057c70d34de8334a463e933a5faa305f6caeed9c',
    'dense.safetensors':'d12568dc7300970a4d3dbb49068ad16cd89b99840b74b026f8e48071e9414f74',
    'tokenizer.json':'5b4e1a8171c81dfd666ae40265b9530c6e0b3d53923fe8ac493dcc84229adf81',
}
FILES = {
    'Xenova/clip-vit-base-patch32': {'onnx/vision_model_quantized.onnx':'vision.onnx'},
    'sentence-transformers/clip-ViT-B-32-multilingual-v1': {
        'onnx/model_quint8_avx2.onnx':'text.onnx',
        '2_Dense/model.safetensors':'dense.safetensors',
        'tokenizer.json':'tokenizer.json',
    }
}

def verified(path,dest):
    if not path.is_file():return False
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()==CHECKSUMS[dest]

def download(repo):
    for name, dest in FILES[repo].items():
        path = MODELS / dest
        if verified(path,dest):
            continue
        print('Downloading',dest,flush=True)
        url = f"https://huggingface.co/{repo}/resolve/{REVISIONS[repo]}/{name}"
        tmp = path.with_suffix('.part')
        with requests.get(url,stream=True,timeout=90) as r, tmp.open('wb') as f:
            r.raise_for_status()
            for chunk in r.iter_content(1024*512):
                f.write(chunk)
        if not verified(tmp,dest):
            raise ValueError('Incomplete download for '+dest)
        tmp.replace(path)

def ready():
    return all((MODELS/n).is_file() for group in FILES.values() for n in group.values())

if __name__=='__main__':
    MODELS.mkdir(exist_ok=True)
    with futures.ThreadPoolExecutor(2) as pool:
        list(pool.map(download, FILES))
    print('Models are ready.')

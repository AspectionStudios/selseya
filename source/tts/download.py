"""Download the four speech assets. prepare.py checks their digests before use."""
from pathlib import Path
import urllib.request,shutil
target=Path(__file__).resolve().parent/'assets'
target.mkdir(exist_ok=True)
url='https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/'
for path in ['tokenizer.json','onnx/model_quantized.onnx','voices/af_heart.bin','voices/am_fenrir.bin']:
    dest=target/Path(path).name
    print(path)
    with urllib.request.urlopen(url+path,timeout=120) as src,dest.with_suffix('.part').open('wb') as dst:shutil.copyfileobj(src,dst)
    dest.with_suffix('.part').replace(dest)

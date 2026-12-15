# Tách dáng người (MODNet onnx) -> ảnh bóng trắng có alpha cho hiệu ứng nháy trắng.
# usage: python3 -I pipeline/matte.py <thư mục in_*.png> <thư mục ra> .cache/models/modnet.onnx
# Model: curl -L -o .cache/models/modnet.onnx https://huggingface.co/Xenova/modnet/resolve/main/onnx/model.onnx
import sys, os, glob, numpy as np, onnxruntime as ort
from PIL import Image
s = ort.InferenceSession(sys.argv[3] if len(sys.argv) > 3 else 'model.onnx')
os.makedirs(sys.argv[2], exist_ok=True)
for f in sorted(glob.glob(os.path.join(sys.argv[1], 'in_*.png'))):
    im = Image.open(f).convert('RGB'); W, H = im.size
    x = np.asarray(im.resize((288, 512), Image.BILINEAR), dtype=np.float32)
    x = ((x - 127.5) / 127.5).transpose(2, 0, 1)[None]
    m = s.run(None, {'input': x})[0][0, 0]
    a = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    a = a.point(lambda v: 255 if v > 110 else (0 if v < 60 else int((v - 60) * 5.1)))
    out = Image.new('RGBA', (W, H), (255, 252, 246, 0)); out.putalpha(a)
    out.save(os.path.join(sys.argv[2], 'w_' + os.path.basename(f)[3:]))

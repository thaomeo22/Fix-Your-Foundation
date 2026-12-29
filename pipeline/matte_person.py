# Bóng trắng CHỈ người (chủ kênh 16/12: không nháy bàn, đèn, đồ vật).
# MODNet cho viền tóc/dáng mịn, nhân với mặt nạ "người" của MediaPipe selfie multiclass (tóc, da, mặt, quần áo; Apache-2.0)
# để bỏ đồ vật dính liền người (bàn, kê tay, đèn).
# usage: python3 -I pipeline/matte_person.py <thư mục in_*.png> <thư mục ra> <.cache/models> [cut]
# cut: ra ảnh người màu thật (nền trong suốt) — để đặt chữ SAU người (hook text, chủ kênh 16/12).
# Model: pip install mediapipe; curl -L -o .cache/models/selfie_multiclass.tflite \
#   https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite
import sys, os, glob, numpy as np, onnxruntime as ort, mediapipe as mp
from PIL import Image, ImageFilter
IN, OUT, M = sys.argv[1], sys.argv[2], sys.argv[3]
CUT = len(sys.argv) > 4 and sys.argv[4] == 'cut'
os.makedirs(OUT, exist_ok=True)
modnet = ort.InferenceSession(os.path.join(M, 'modnet.onnx'))
V = mp.tasks.vision
seg = V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=os.path.join(M, 'selfie_multiclass.tflite')),
    output_confidence_masks=True, output_category_mask=False))
for f in sorted(glob.glob(os.path.join(IN, 'in_*.png'))):
    im = Image.open(f).convert('RGB'); W, H = im.size
    x = np.asarray(im.resize((288, 512), Image.BILINEAR), dtype=np.float32)
    m = modnet.run(None, {'input': (((x - 127.5) / 127.5).transpose(2, 0, 1)[None])})[0][0, 0]
    a = np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)
    a = np.clip((a - 60) / 50, 0, 1)
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(np.asarray(im))))
    p = sum(np.squeeze(r.confidence_masks[i].numpy_view()) for i in (1, 2, 3, 4))  # tóc, da người, da mặt, quần áo
    p = Image.fromarray((np.clip(p, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    p = p.point(lambda v: 255 if v > 140 else (0 if v < 90 else int((v - 90) * 5.1)))
    p = p.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4))  # nới nhẹ để không ăn vào viền MODNet
    alpha = (a * np.asarray(p, np.float32)).astype(np.uint8)
    out = im.convert('RGBA') if CUT else Image.new('RGBA', (W, H), (255, 252, 246, 0))
    out.putalpha(Image.fromarray(alpha))
    out.save(os.path.join(OUT, 'w_' + os.path.basename(f)[3:]))
    print(os.path.basename(f), flush=True)

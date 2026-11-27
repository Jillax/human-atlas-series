# -*- coding: utf-8 -*-
import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

im = Image.open(r"D:\03_工作项目\做视频\全中国分布1\scripts\parts\_soft_t21.jpg")
a = np.array(im.convert("L"))
ink = (a[:, 150:280] < 110).mean(axis=1)
ys = np.where(ink > 0.015)[0]
bands = []
s = p = int(ys[0])
for y in ys[1:]:
    y = int(y)
    if y <= p + 3:
        p = y
    else:
        if p - s >= 4 and (s + p) // 2 > 130:
            bands.append((s + p) // 2)
        s = p = y
if p - s >= 4:
    bands.append((s + p) // 2)

ocr = RapidOCR()

def read_cell(box):
    cell = im.crop(box).resize((box[2] - box[0]) * 3, Image.Resampling.LANCZOS) if False else None
    crop = im.crop(box)
    crop = crop.resize((crop.width * 3, crop.height * 3), Image.Resampling.LANCZOS)
    # save temp
    path = r"D:\03_工作项目\做视频\全中国分布1\scripts\parts\_cell.png"
    crop.save(path)
    res, _ = ocr(path)
    texts = []
    if res:
        res = sorted(res, key=lambda it: sum(p[0] for p in it[0]))
        texts = [it[1] for it in res]
    return " ".join(texts)

for i, y in enumerate(bands):
    name = read_cell((145, y - 14, 310, y + 16))
    rev = read_cell((500, y - 14, 760, y + 16))
    print(f"{i:02d}\t{name}\t{rev}")

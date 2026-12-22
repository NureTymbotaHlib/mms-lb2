"""Кадри з готового відео та архів rezultaty.zip для звіту."""
import os
import platform
import zipfile

import cv2

video = cv2.VideoCapture("output/traffic_detected.avi")
total = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
print("Кадрів у новому відео:", total)
for i, share in enumerate((0.1, 0.5, 0.9), 1):
    video.set(cv2.CAP_PROP_POS_FRAMES, int(total * share))
    ok, frame = video.read()
    if ok:
        cv2.imwrite("output/frame_%d.png" % i, frame)
video.release()

with open("results/system.txt", "w", encoding="utf-8") as f:
    f.write("%s\n%s\nPython %s\n" % (platform.platform(), platform.processor(), platform.python_version()))

with zipfile.ZipFile("rezultaty.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for folder in ("output", "results", "screenshots"):
        for root, _, names in os.walk(folder):
            for name in names:
                z.write(os.path.join(root, name))
print("Архів: rezultaty.zip, %.0f МБ" % (os.path.getsize("rezultaty.zip") / 1e6))

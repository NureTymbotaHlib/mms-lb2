"""Порівняння minimum_percentage_probability та detection_speed.

python compare.py photo   - на зображенні image2.jpg
python compare.py video   - на відео traffic-mini.mp4
"""
import csv
import os
import sys
import time
from collections import Counter

from imageai.Detection import ObjectDetection, VideoObjectDetection
from video_rgb import VideoRGB

SPEEDS = ["normal", "fast", "faster", "fastest", "flash"]
MODEL = os.path.join(os.getcwd(), "models", "yolo.h5")
IMAGE = os.path.join(os.getcwd(), "input", "image2.jpg")
VIDEO = os.path.join(os.getcwd(), "input", "traffic-mini.mp4")
OUT = os.path.join(os.getcwd(), "output")


def load(cls, speed):
    detector = cls()
    detector.setModelTypeAsYOLOv3()
    detector.setModelPath(MODEL)
    detector.loadModel(detection_speed=speed)
    return detector


def save(name, header, rows):
    with open(os.path.join("results", name), "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows([header] + rows)


def classes(names):
    return ", ".join("%s %d" % pair for pair in Counter(names).most_common())


def detect_photo(detector, probability, name):
    start = time.time()
    found = detector.detectObjectsFromImage(
        input_image=IMAGE,
        output_image_path=os.path.join(OUT, name),
        minimum_percentage_probability=probability)
    return found, time.time() - start


def photo():
    print("Вплив minimum_percentage_probability (detection_speed = normal)")
    detector = load(ObjectDetection, "normal")
    rows = []
    for p in (10, 30, 50, 70, 90):
        found, _ = detect_photo(detector, p, "prob_%d.jpg" % p)
        average = sum(float(o["percentage_probability"]) for o in found) / max(len(found), 1)
        rows.append([p, len(found), round(average, 1), classes(o["name"] for o in found)])
        print("%3d %% | об'єктів: %3d | середня ймовірність: %5.1f %% | %s" % tuple(rows[-1]))
    save("photo_probability.csv", ["Поріг, %", "Об'єктів", "Середня ймовірність, %", "Класи"], rows)

    print()
    print("Вплив detection_speed (minimum_percentage_probability = 30)")
    rows = []
    for speed in SPEEDS:
        detector = load(ObjectDetection, speed)
        detect_photo(detector, 30, "speed_%s.jpg" % speed)  # перший запуск повільніший, не враховуємо
        times = []
        for _ in range(5):
            found, seconds = detect_photo(detector, 30, "speed_%s.jpg" % speed)
            times.append(seconds)
        rows.append([speed, round(sorted(times)[2], 3), len(found), classes(o["name"] for o in found)])
        print("%-8s| час: %6.3f с | об'єктів: %3d | %s" % tuple(rows[-1]))
    save("photo_speed.csv", ["detection_speed", "Час, с", "Об'єктів", "Класи"], rows)


def detect_video(detector, probability):
    counts = []
    start = time.time()
    detector.detectObjectsFromVideo(
        input_file_path=VIDEO,
        camera_input=VideoRGB(VIDEO),
        save_detected_video=False,
        frames_per_second=30,
        minimum_percentage_probability=probability,
        per_frame_function=lambda number, array, count: counts.append(len(array)))
    seconds = time.time() - start
    return seconds, len(counts), sum(counts) / max(len(counts), 1)


def video():
    header = ["Час, с", "Кадрів", "Кадрів за секунду", "Об'єктів у середньому за кадр"]
    rows_p, rows_s = [], []
    print("Відео traffic-mini.mp4")
    for speed in SPEEDS:
        detector = load(VideoObjectDetection, speed)
        for p in ((30, 50, 70) if speed == "normal" else (30,)):
            seconds, frames, average = detect_video(detector, p)
            row = [round(seconds, 1), frames, round(frames / seconds, 2), round(average, 2)]
            print("%-8s| поріг %d %% | час: %6.1f с | кадрів: %d | %5.2f кадр/с | об'єктів за кадр: %5.2f"
                  % tuple([speed, p] + row), flush=True)
            if speed == "normal":
                rows_p.append([p] + row)
            if p == 30:
                rows_s.append([speed] + row)
    save("video_probability.csv", ["Поріг, %"] + header, rows_p)
    save("video_speed.csv", ["detection_speed"] + header, rows_s)


if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    {"photo": photo, "video": video}[sys.argv[1]]()

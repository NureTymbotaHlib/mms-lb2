"""Підготовка: бібліотеки, моделі, фото та відео. Запускається з start.bat."""
import hashlib
import os
import platform
import struct
import subprocess
import sys
import urllib.request

RELEASE = "https://github.com/OlafenwaMoses/ImageAI/releases/download/1.0/"
RAW = "https://raw.githubusercontent.com/OlafenwaMoses/ImageAI/master/"
FILES = [
    ("models/resnet50_weights_tf_dim_ordering_tf_kernels.h5",
     RELEASE + "resnet50_weights_tf_dim_ordering_tf_kernels.h5",
     "bdc6c9f787f9f51dffd50d895f86e469cc0eb8ba95fd61f0801b1a264acb4819"),
    ("models/yolo.h5", RELEASE + "yolo.h5",
     "bcfda0f438f0a3db74a5e99ad9c6cd62e4773efdd6beee5ef13b5ad7cfb994f0"),
    ("input/image1.jpg", RAW + "data-images/1.jpg",
     "102ce89a6b46a4f201eccdad472bae077ec9171a6d1ec136b98ff29d39c2684f"),
    ("input/image2.jpg", RAW + "data-images/5.jpg",
     "b041d8c01473b72e2ea2f909174a4d2e5cdefae9a3d5abd06a9db91755392ad3"),
    ("input/image3.jpg", RAW + "data-images/image3.jpg",
     "127174410c78bf6f59b3fb1f325f01cd12259bc4931bb0ab26caef8e8e3b8b68"),
    ("input/traffic.mp4", RAW + "data-videos/traffic.mp4",
     "185f562ed82a874f72cb361dde93254b64027a0656b304f0cad7c9b4c7fcbae6"),
    ("input/traffic-mini.mp4", RAW + "data-videos/traffic-mini.mp4",
     "fb76d926491d347fb3837f7d3b1740891230bd814322b3482d159c0b7b3c5b97"),
]


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def ready(path, digest):
    return os.path.isfile(path) and sha256(path) == digest


def download(path, url, digest):
    if ready(path, digest):
        print("  є:", path)
        return
    print("  завантаження:", path, flush=True)
    part = path + ".part"
    for attempt in range(3):
        try:
            # curl є у Windows 10/11 і використовує системні сертифікати
            if subprocess.call(["curl", "-L", "--fail", "--retry", "3", "-#", "-o", part, url]) != 0:
                raise OSError("curl")
        except OSError:
            try:
                urllib.request.urlretrieve(url, part)
            except OSError as error:
                print("  помилка:", error)
                continue
        if ready(part, digest):
            os.replace(part, path)
            return
        print("  файл пошкоджений, повторюю")
    sys.exit("Не вдалося завантажити " + path + ". Перевір інтернет і запусти start.bat ще раз.")


def main():
    print("Python", platform.python_version(), "|", platform.platform())
    if sys.version_info[:2] != (3, 7) or struct.calcsize("P") != 8:
        sys.exit("Потрібен Python 3.7, 64 біти.")
    if not os.getcwd().isascii():
        sys.exit("У шляху до папки є кирилиця. Перенеси папку в C:\\ImAi і запусти start.bat звідти.")
    for folder in ("models", "input", "output", "results", "screenshots"):
        os.makedirs(folder, exist_ok=True)

    print("1/3 Бібліотеки (кілька хвилин)", flush=True)
    pip = [sys.executable, "-m", "pip", "--disable-pip-version-check", "install", "-q"]
    if subprocess.call(pip + ["-r", "requirements.txt"]) != 0:
        sys.exit("Бібліотеки не встановилися. Надішли фото цього вікна.")

    print("2/3 Моделі, фото та відео (близько 370 МБ)", flush=True)
    for item in FILES:
        download(*item)

    print("3/3 Перевірка", flush=True)
    code = ("import tensorflow as tf, keras, cv2, imageai.Prediction, imageai.Detection;"
            "print('TensorFlow', tf.__version__, '| Keras', keras.__version__, '| OpenCV', cv2.__version__)")
    if subprocess.call([sys.executable, "-c", code], stderr=open("results/setup_err.txt", "w")) != 0:
        sys.exit("TensorFlow не запустився. Встанови Microsoft Visual C++ Redistributable (x64):\n"
                 "https://aka.ms/vs/17/release/vc_redist.x64.exe\n"
                 "і запусти start.bat ще раз. Якщо не допоможе, надішли файл results\\setup_err.txt")
    print("Готово.")


if __name__ == "__main__":
    main()

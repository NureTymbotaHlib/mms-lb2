import cv2


class VideoRGB:
    """Відео з кадрами у форматі RGB.

    OpenCV читає кадри як BGR, а ImageAI 2.1.5 очікує RGB. Без перетворення
    червоний і синій кольори у новому відео поміняні місцями.
    """

    def __init__(self, path):
        self.video = cv2.VideoCapture(path)

    def read(self):
        ok, frame = self.video.read()
        return ok, cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) if ok else None

    def isOpened(self):
        return self.video.isOpened()

    def get(self, prop):
        return self.video.get(prop)

    def release(self):
        self.video.release()

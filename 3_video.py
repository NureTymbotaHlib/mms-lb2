from imageai.Detection import VideoObjectDetection
from video_rgb import VideoRGB
import os

execution_path = os.getcwd()
video_file = os.path.join(execution_path, "input", "traffic.mp4")


def per_frame(frame_number, output_array, output_count):
    print("Кадр", frame_number, "| об'єктів:", len(output_array), "|", output_count)


def per_second(second_number, output_arrays, count_arrays, average_output_count):
    print("--- Секунда", second_number, "| у середньому за кадр:", average_output_count)


detector = VideoObjectDetection()
detector.setModelTypeAsYOLOv3()
detector.setModelPath(os.path.join(execution_path, "models", "yolo.h5"))
detector.loadModel()

video_path = detector.detectObjectsFromVideo(
    input_file_path=video_file,
    camera_input=VideoRGB(video_file),  # правильні кольори кадрів
    output_file_path=os.path.join(execution_path, "output", "traffic_detected"),
    frames_per_second=20,
    log_progress=True,
    minimum_percentage_probability=30,
    per_frame_function=per_frame,
    per_second_function=per_second
)
print("Новий відеофайл:", os.path.basename(video_path))

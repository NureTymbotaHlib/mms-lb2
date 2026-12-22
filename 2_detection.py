from imageai.Detection import ObjectDetection
import os

execution_path = os.getcwd()
in_path = os.path.join(execution_path, "input")
out_path = os.path.join(execution_path, "output")

detector = ObjectDetection()
detector.setModelTypeAsYOLOv3()
detector.setModelPath(os.path.join(execution_path, "models", "yolo.h5"))
detector.loadModel()


def show(detections):
    for obj in detections:
        box = [int(v) for v in obj["box_points"]]
        print(obj["name"], ":", round(float(obj["percentage_probability"]), 2), box)
    print("Усього об'єктів:", len(detections))


# 1. Усі об'єкти на зображенні
detections = detector.detectObjectsFromImage(
    input_image=os.path.join(in_path, "image2.jpg"),
    output_image_path=os.path.join(out_path, "image2_new.jpg"),
    minimum_percentage_probability=30
)
print("Виявлення об'єктів на image2.jpg (YOLOv3)")
show(detections)

# 2. Лише обрані об'єкти: люди та собаки
custom = detector.CustomObjects(person=True, dog=True)
detections = detector.detectCustomObjectsFromImage(
    custom_objects=custom,
    input_image=os.path.join(in_path, "image3.jpg"),
    output_image_path=os.path.join(out_path, "image3_custom.jpg"),
    minimum_percentage_probability=30
)
print()
print("Лише person і dog на image3.jpg")
show(detections)

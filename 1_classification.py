from imageai.Prediction import ImagePrediction
import os

execution_path = os.getcwd()
im_path = os.path.join(execution_path, "input", "image1.jpg")

prediction = ImagePrediction()
prediction.setModelTypeAsResNet()
prediction.setModelPath(os.path.join(
    execution_path, "models", "resnet50_weights_tf_dim_ordering_tf_kernels.h5"))
prediction.loadModel()

predictions, probabilities = prediction.predictImage(im_path, result_count=5)

print("Класифікація зображення image1.jpg (ResNet)")
for name, prob in zip(predictions, probabilities):
    print(name, ":", round(float(prob), 2))

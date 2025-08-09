from ultralytics import YOLO
from ultralytics.data.split import autosplit

autosplit(path="/Users/sean/Blender/AI/ALLIMG", weights=(0.8, 0.15, 0.05), annotated_only=True)
# Create a new YOLO11n-OBB model from scratch
model = YOLO("yolo11n-obb.yaml")

# Train the model on the DOTAv1 dataset
results = model.train(data="/Users/sean/Blender/AI/FTC.yaml", epochs=300, imgsz=1024)

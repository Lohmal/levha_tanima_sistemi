import cv2
import numpy as np
import onnxruntime as ort

# Load model
sess = ort.InferenceSession("models/best.onnx")
input_name = sess.get_inputs()[0].name
print(f"Input: {input_name}, shape: {sess.get_inputs()[0].shape}")

# Test with dummy image
img = np.random.randn(1, 3, 320, 320).astype(np.float32)
outputs = sess.run(None, {input_name: img})
print(f"Output shape: {outputs[0].shape}")
print("Model works!")
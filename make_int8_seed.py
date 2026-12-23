import onnxruntime as ort
from onnxruntime.quantization import (quantize_static, QuantFormat, QuantType,
                                      CalibrationDataReader)
from torch.utils.data import random_split
from torchvision import datasets, transforms
import torch

data = datasets.EuroSAT(root="data", download=False, transform=transforms.ToTensor())
gen = torch.Generator().manual_seed(42)
train_set, val_set, test_set = random_split(data, [0.7, 0.15, 0.15], generator=gen)

class Calib(CalibrationDataReader): #feeder hands 100 example images, one at a time
    def __init__(self, model_path):
        self.name = ort.InferenceSession(model_path).get_inputs()[0].name
        self.images = iter([train_set[i][0].numpy()[None] for i in range(100)])
                            #takes image number and turns into number
    def get_next(self):
        x = next(self.images, None)
        return None if x is None else {self.name: x}

for name in ["small", "medium", "large"]:
    for seed in [1, 2]:
        src = f"onnx/{name}_s{seed}.onnx"
        quantize_static(src, f"onnx/{name}_s{seed}_int8.onnx", Calib(src),
                        quant_format=QuantFormat.QDQ, per_channel=True, 
                        weight_type=QuantType.QInt8, activation_type=QuantType.QInt8)
        print("saved", name, seed, "int8")

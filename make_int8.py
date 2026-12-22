import torch
import onnxruntime as ort
from onnxruntime.quantization import CalibrationDataReader
from torch.utils.data import random_split
from torchvision import datasets, transforms
from onnxruntime.quantization import quantize_static, QuantFormat, QuantType

data = datasets.EuroSAT(root="data", download=False, transform=transforms.ToTensor())
gen = torch.Generator().manual_seed(42)
train_set, val_set, test_set = random_split(data, [0.7, 0.15, 0.15], generator=gen)

class Calib(CalibrationDataReader):
    def __init__(self, model_path, n=100):
        name = ort.InferenceSession(model_path).get_inputs()[0].name
        self.items = iter([{name: train_set[i][0].unsqueeze(0).numpy()} for i in range(n)])

    def get_next(self):
        return next(self.items, None)



for name in ["small", "medium", "large"]:
    src = f"onnx/{name}.onnx"
    quantize_static(src, f"onnx/{name}_int8.onnx", Calib(src),
                    quant_format=QuantFormat.QDQ,
                    per_channel=True,
                    weight_type=QuantType.QInt8,
                    activation_type=QuantType.QInt8)
print("saved", name, "int8")

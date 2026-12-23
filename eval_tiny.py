import numpy as np
import onnxruntime as ort
import torch
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms

data = datasets.EuroSAT(root="data", download=False, transform=transforms.ToTensor())
gen = torch.Generator().manual_seed(42)
train_set, val_set, test_set = random_split(data, [0.7, 0.15, 0.15], generator=gen)
val_loader = DataLoader(val_set, batch_size=1)

def onnx_accuract(path):
    session = ort.InferenceSession(path)
    name = session.get_inputs()[0].name
    correct = 0
    for x, y in val_loader:
        out = session.run(None, {name: x.numpy()})[0]
        correct += (out.argmax(axis=1) == y.numpy()).sum()
    return correct / len(val_set)

for size in ["tiny", "micro"]:
    floats, int8s = [], []
    for seed in [42, 1, 2]:
        floats.append(onnx_accuract(f"onnx/{size}_s{seed}.onnx"))
        int8s.append(onnx_accuract(f"onnx/{size}_s{seed}_int8.onnx"))
    print(size, "float", [f"{a:.1%}" for a in floats], f"avg  {sum(floats)/3:.1%}")
    print(size, "int8", [f"{a:.1%}" for a in int8s], f"avg  {sum(int8s)/3:.1%}")



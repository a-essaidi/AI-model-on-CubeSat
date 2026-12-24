import torch
import torch.nn as nn

def build_model(c):
    return nn.Sequential(
        nn.Conv2d(3, c, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(c, 2*c, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(2*c, 2*c, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.AdaptiveAvgPool2d(1), nn.Flatten(),
        nn.Linear(2*c, 10),
    )

example = torch.zeros(1, 3, 64, 64)

for name, c in [("micro", 2), ("tiny", 4), ("small", 8), ("medium", 16), ("large", 32)]:
    model = build_model(c)
    model.load_state_dict(torch.load(f"models/{name}50_42.pt"))
    model.eval()
    torch.onnx.export(model, (example,), f"onnx/{name}50.onnx",
                      opset_version=13, dynamo=False)
    print("saved", name)

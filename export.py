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

for name, c in [("small", 8), ("medium", 16), ("large", 32)]:
    model = build_model(c)
    model.load_state_dict(torch.load(f"models/{name}_42.pt", map_location="cpu"))
    model.eval()
    example = torch.zeros(1, 3, 64, 64)
    torch.onnx.export(model, (example,), f"onnx/{name}.onnx",
                      opset_version=13, dynamo=False)
    print("saved", name)
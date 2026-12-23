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
    #dummy black image as a model for the input shape 1 image, 3 colours, 64x64

for name, c in [("small", 8), ("medium", 16), ("large", 32)]: #for each size
    for seed in [1, 2]: #for each seed
        model = build_model(c)
        model.load_state_dict(torch.load(f"models/{name}_{seed}.pt")) #pours saved weights in empty model
        model.eval()
        torch.onnx.export(model, (example,), f"onnx/{name}_s{seed}.onnx",
                          opset_version=13, dynamo=False) #exporter setting that ST tools accept



import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms

device = "mps" if torch.backends.mps.is_available() else "cpu"
data = datasets.EuroSAT(root="data", download=False, transform=transforms.ToTensor())
gen = torch.Generator().manual_seed(42)
train_set, val_set, test_set = random_split(data, [0.7, 0.15, 0.15], generator=gen)
val_loader = DataLoader(val_set, batch_size=64)

def quantize(w):
    scale = w.abs().max() / 127
    return torch.round(w / scale) * scale

#LOAD MODEL AND ROUND ITS WEIGHTS

def build_model(c):
    return nn.Sequential(
        nn.Conv2d(3, c, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(c, 2*c, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(2*c, 2*c, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.AdaptiveAvgPool2d(1), nn.Flatten(),
        nn.Linear(2*c, 10),
    )

def round_model(model):
    with torch.no_grad():
        for p in model.parameters():
            p.copy_(quantize(p))

#MEASURE ACCURACY
def accuracy(model):
    model.to(device)
    model.eval()
    correct = 0
    with torch.no_grad():
        for x, y in val_loader:
            correct += (model(x.to(device)).argmax(1).cpu() == y).sum().item()
    return correct / len(val_set)


#GENERATE TABLE
for name, c in [("small", 8), ("medium", 16), ("large", 32)]:
    befores, afters = [], []
    for seed in [42, 1, 2]:
        model = build_model(c)
        model.load_state_dict(torch.load(f"models/{name}_{seed}.pt", map_location="cpu"))
        befores.append(accuracy(model))
        round_model(model)
        afters.append(accuracy(model))
        print(name, seed, f"before {befores[-1]:.1%}   after {afters[-1]:.1%}")
    print(f"{name} AVERAGE   before {sum(befores)/3:.1%}   after{sum(afters)/3:.1%}")



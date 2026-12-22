import torch
import torch.nn as nn
import random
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

model = build_model(16)
model.load_state_dict(torch.load("models/medium_42.pt", map_location="cpu"))
model.eval()

image, label = random.choice(val_set)
with torch.no_grad():
    probs = torch.softmax(model(image.unsqueeze(0)), dim=1)[0]
best = probs.argmax().item()

print("real answer: ", data.classes[label])
print("AI answer  : ", data.classes[best], f"{probs[best]:.0%} sure")
transforms.ToPILImage()(image).resize((256, 256)).save("results/demo.png")



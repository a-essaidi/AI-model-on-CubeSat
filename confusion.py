import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms
import matplotlib.pyplot as plt #drawing tool 
from sklearn.metrics import confusion_matrix

device = "mps" if torch.backends.mps.is_available() else "cpu"
data = datasets.EuroSAT(root="data", download=False, transform=transforms.ToTensor())
gen = torch.Generator().manual_seed(42)
train_set, val_set, test_set = random_split(data, [0.7, 0.15, 0.15], generator = gen)

val_loader = DataLoader(val_set, batch_size=64)

#MODEL AND ITS SAVED WEIGHTS
model = nn.Sequential(
    nn.Conv2d(3, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
    nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
    nn.Conv2d(32, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
    nn.AdaptiveAvgPool2d(1), nn.Flatten(),
    nn.Linear(32, 10),
).to(device)
model.load_state_dict(torch.load("models/baseline.pt", map_location=device))
model.eval()

#COLLECT EVERY GUESS
all_guesses = []
all_labels = []
with torch.no_grad():
    for x, y in val_loader:
        guesses = model(x.to(device)).argmax(1).cpu()
        all_guesses.extend(guesses.tolist())
        all_labels.extend(y.tolist())

print(len(all_guesses), len(all_labels))

#TABLE AND PICTURE GENERATION
cm = confusion_matrix(all_labels, all_guesses)
print(cm)

fig, ax = plt.subplots(figsize=(9,8))
ax.imshow(cm, cmap="Blues")

ax.set_xticks(range(10))
ax.set_yticks(range(10))
ax.set_xticklabels(data.classes, rotation=90)
ax.set_yticklabels(data.classes)
ax.set_xlabel("Model's guess")
ax.set_ylabel("True class")

for i in range(10):
    for j in range(10):
        ax.text(j, i, cm[i, j], ha="center", va="center", 
                color="white" if cm[i, j] > cm.max()/2 else "black")
        
plt.tight_layout()
plt.savefig("results/confusion.png")
plt.show()
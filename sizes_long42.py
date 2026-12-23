import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms

device = "mps" if torch.backends.mps.is_available() else "cpu"
#device is mps (Mac GPU) if available otherwise, CPU
data = datasets.EuroSAT(root="data", download=False, transform=transforms.ToTensor())
# (folder where images are, don't download them, turn each image into a tensor (grid))
gen = torch.Generator().manual_seed(42)

train_set, val_set, test_set = random_split(data, [0.7, 0.15, 0.15], generator=gen)
train_loader = DataLoader(train_set, batch_size=64, shuffle=True)
val_loader = DataLoader(val_set, batch_size=64)

#MODEL
def build_model(c):
    return nn.Sequential(
        nn.Conv2d(3, c, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(c, 2*c, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(2*c, 2*c, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.AdaptiveAvgPool2d(1), nn.Flatten(),
        nn.Linear(2*c, 10),
    )

#COUNT WEIGHTS
def count_weights(model):
    return sum(p.numel() for p in model.parameters())

#TRAINING FUNCTION
def train_model(model):
    loss_fn = nn.CrossEntropyLoss() #function that measures mistakes
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

    #TRAINING LOOP
    for epoch in range(50):
        model.train()
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            loss = loss_fn(model(x), y)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        #validation check
        model.eval()
        correct = 0
        with torch.no_grad():
            for x, y in val_loader:
                correct += (model(x.to(device)).argmax(1).cpu() == y).sum().item()
        print(f"epoch {epoch+1}: last loss {loss.item():.3f}, val accuracy {correct/len(val_set):.1%}")

    return correct / len(val_set)

#TRAIN THREE SIZES
results = []

for name, c in [("micro", 2), ("small", 8), ("medium", 16), ("large", 32)]:
    accs = []
    for seed in [42]:
        print("training", name, "seed", seed)
        torch.manual_seed(seed)
        model = build_model(c).to(device)
        accs.append(train_model(model))
        torch.save(model.state_dict(), f"models/{name}50_{seed}.pt")
    average = sum(accs) / len(accs)
    results.append((name, count_weights(model), average, min(accs), max(accs)))

print("size     weights   average   worst   best")
for name, weights, average, worst, best in results:
    print(f"{name:8}50 {weights:7}   {average:.1%}   {worst:.1%}   {best:.1%}")
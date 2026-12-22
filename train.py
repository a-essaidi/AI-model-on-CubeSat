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
model = nn.Sequential(
    nn.Conv2d(3, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        #3 colors grids, 16 pattern finders, 3x3 window, NegativeTo0(), KeepBigNum()
    nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
    nn.Conv2d(32, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
    nn.AdaptiveAvgPool2d(1), nn.Flatten(), #How strongly was pattern seen in whole image, reshapes into a list of number
    nn.Linear(32, 10), #from 32 numbers to 10 scores
).to(device)

print(sum(p.numel() for p in model.parameters()), "weights")

#LOSS AND STEPPER
loss_fn = nn.CrossEntropyLoss() #funtion that measures mistakes
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

#TRAINING LOOP
for epoch in range(20):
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

torch.save(model.state_dict(), "models/baseline.pt")

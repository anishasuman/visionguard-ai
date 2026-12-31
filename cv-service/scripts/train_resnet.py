"""
Beginner note (Anisha):
ResNet is a classification model: it answers "what is in this image?"
I use transfer learning: take a ResNet18 already trained on ImageNet,
freeze its old layers, and train only a new final layer for my classes.
This works well even with a small dataset, which is perfect for a fresher.
"""
# pip install -r requirements-ml.txt
# python scripts/train_resnet.py --data data/classification --epochs 5

import argparse
from pathlib import Path

import torch
from torch import nn, optim
from torchvision import datasets, models, transforms


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--output", default="resnet18_classifier.pt")
    args = parser.parse_args()

    transform = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.RandomHorizontalFlip(),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )
    train_data = datasets.ImageFolder(Path(args.data) / "train", transform)
    val_data = datasets.ImageFolder(Path(args.data) / "val", transform)
    train_loader = torch.utils.data.DataLoader(train_data, batch_size=16, shuffle=True)
    val_loader = torch.utils.data.DataLoader(val_data, batch_size=16)

    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    for parameter in model.parameters():
        parameter.requires_grad = False
    model.fc = nn.Linear(model.fc.in_features, len(train_data.classes))

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.fc.parameters(), lr=0.001)

    for epoch in range(args.epochs):
        model.train()
        total_loss = 0.0
        for images, labels in train_loader:
            optimizer.zero_grad()
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        model.eval()
        correct = total = 0
        with torch.no_grad():
            for images, labels in val_loader:
                predicted = model(images).argmax(dim=1)
                correct += (predicted == labels).sum().item()
                total += labels.size(0)
        accuracy = correct / total if total else 0
        print(f"Epoch {epoch + 1}: loss={total_loss:.3f} val_accuracy={accuracy:.2%}")

    torch.save(
        {"state_dict": model.state_dict(), "classes": train_data.classes}, args.output
    )
    print(f"Saved: {args.output} | classes: {train_data.classes}")


if __name__ == "__main__":
    main()

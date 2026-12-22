#!/usr/bin/env python3
"""用 PyTorch 拟合二次函数：反向传播与 Adam 的最小示例。"""
import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

from pathlib import Path

import matplotlib.pyplot as plt
import torch
from torch import nn


def main() -> None:
    assets = Path("assets")
    assets.mkdir(exist_ok=True)
    torch.manual_seed(42)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    # 1. 数据：y = 2x^2 - 3x + 1 + noise
    x = torch.linspace(-3, 3, 200).unsqueeze(1)
    y = 2 * x**2 - 3 * x + 1 + 0.4 * torch.randn_like(x)

    # 2. 手算梯度与 autograd 对照（线性小例子）
    weight = torch.tensor(1.5, requires_grad=True)
    bias = torch.tensor(-0.2, requires_grad=True)
    x_lin = torch.tensor([-2.0, -1.0, 0.0, 1.0, 2.0])
    y_lin = 2 * x_lin - 1
    linear_loss = ((weight * x_lin + bias - y_lin) ** 2).mean()
    linear_loss.backward()
    pred = weight.detach() * x_lin + bias.detach()
    manual_dw = (2 * (pred - y_lin) * x_lin).mean()
    manual_db = (2 * (pred - y_lin)).mean()
    assert torch.allclose(weight.grad, manual_dw)
    assert torch.allclose(bias.grad, manual_db)
    print("gradient check:", float(weight.grad), float(manual_dw), float(bias.grad), float(manual_db))

    # 3. 模型：1 -> 32 (Tanh) -> 1
    model = nn.Sequential(nn.Linear(1, 32), nn.Tanh(), nn.Linear(32, 1)).to(device)
    loss_fn = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.02)
    x_train, y_train = x.to(device), y.to(device)

    losses = []
    for epoch in range(1500):
        optimizer.zero_grad()
        loss = loss_fn(model(x_train), y_train)
        loss.backward()
        optimizer.step()
        if epoch % 20 == 0:
            losses.append(loss.item())
        if epoch % 500 == 0:
            print(f"epoch {epoch:4d}  loss {loss.item():.5f}")

    with torch.no_grad():
        pred_curve = model(x_train).cpu().numpy()
    print("final MSE:", loss_fn(model(x_train), y_train).item())

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].plot(losses)
    axes[0].set_xlabel("checkpoint (per 20 steps)")
    axes[0].set_ylabel("MSE")
    axes[0].set_title("training loss")
    axes[1].scatter(x.numpy(), y.numpy(), s=10, alpha=0.5, label="data")
    axes[1].plot(x.numpy(), pred_curve, color="tab:red", linewidth=2, label="prediction")
    axes[1].set_xlabel("x")
    axes[1].set_ylabel("y")
    axes[1].set_title("fit: y = 2x^2 - 3x + 1 + noise")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(assets / "fit_and_loss.png", dpi=150)
    print("saved", assets / "fit_and_loss.png")


if __name__ == "__main__":
    main()

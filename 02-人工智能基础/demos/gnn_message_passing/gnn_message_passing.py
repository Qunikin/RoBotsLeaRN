#!/usr/bin/env python3
"""GCN 风格消息传递最小示例：4 个节点，2 层，纯 NumPy。"""
import numpy as np


def gcn_layer(A: np.ndarray, X: np.ndarray, W: np.ndarray) -> np.ndarray:
    """H = ReLU(D^{-1/2}(A+I)D^{-1/2} X W)。"""
    A_hat = A + np.eye(A.shape[0])
    D = np.diag(1.0 / np.sqrt(A_hat.sum(axis=1)))
    H = D @ A_hat @ D @ X @ W
    return np.maximum(H, 0)


def main() -> None:
    rng = np.random.default_rng(0)
    # 无向图 0-1-2-3，邻接矩阵不包含自环
    A = np.array(
        [
            [0, 1, 0, 0],
            [1, 0, 1, 0],
            [0, 1, 0, 1],
            [0, 0, 1, 0],
        ],
        dtype=float,
    )
    X = rng.normal(size=(4, 3))  # 4 个节点，每节点 3 维特征
    W1 = rng.normal(size=(3, 8))
    W2 = rng.normal(size=(8, 2))

    H1 = gcn_layer(A, X, W1)
    H2 = gcn_layer(A, H1, W2)
    print("input X:", X.shape)
    print("layer 1:", H1.shape)
    print("layer 2 / node embeddings:", H2.shape)
    print(np.round(H2, 3))


if __name__ == "__main__":
    main()

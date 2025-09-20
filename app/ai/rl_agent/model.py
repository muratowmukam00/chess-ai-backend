import torch
import torch.nn as nn
import torch.nn.functional as F


class ChessPolicyValueNet(nn.Module):
    """
    Нейросеть для шахматного агента:
    - Вход: (8, 8, 12) тензор (позиция)
    - Выход:
        * policy_logits: вероятности для 4672 возможных ходов
        * value: оценка позиции от -1 до 1
    """

    def __init__(self):
        super().__init__()

        # 1. Сверточные слои для извлечения признаков из доски
        self.conv1 = nn.Conv2d(12, 64, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(64, 128, kernel_size=3, padding=1)

        # 2. Общий embedding доски
        self.fc1 = nn.Linear(128 * 8 * 8, 512)

        # 3. "Голова" policy — распределение по ходам
        # (максимум ~4672 ходов в шахматах, фиксируем)
        self.policy_head = nn.Linear(512, 4672)

        # 4. "Голова" value — оценка позиции
        self.value_head = nn.Linear(512, 1)

    def forward(self, x: torch.Tensor):
        """
        :param x: вход [batch, 8, 8, 12]
        :return: policy_logits [batch, 4672], value [batch, 1]
        """
        # Переставим каналы: (B, H, W, C) → (B, C, H, W)
        x = x.permute(0, 3, 1, 2)

        # Сверточные слои
        x = F.relu(self.conv1(x))
        x = F.relu(self.conv2(x))

        # Вектор признаков
        x = x.reshape(x.size(0), -1)
        x = F.relu(self.fc1(x))

        # Policy и Value
        policy_logits = self.policy_head(x)
        value = torch.tanh(self.value_head(x))  # в диапазоне [-1, 1]

        return policy_logits, value

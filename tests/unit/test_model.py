import torch

from app.ai.rl_agent.model import ChessPolicyValueNet


def test_model_forward_shapes():
    model = ChessPolicyValueNet()

    # Вход: одна позиция (batch=1)
    x = torch.zeros((1, 8, 8, 12), dtype=torch.float32)

    policy_logits, value = model(x)

    # Проверяем размеры выхода
    assert policy_logits.shape == (1, 4672)
    assert value.shape == (1, 1)


def test_model_value_range():
    model = ChessPolicyValueNet()
    x = torch.randn((2, 8, 8, 12))  # batch=2

    _, value = model(x)

    # Значения должны быть в диапазоне [-1, 1]
    assert torch.all(value <= 1.0)
    assert torch.all(value >= -1.0)

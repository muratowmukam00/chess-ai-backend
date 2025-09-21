import pytest
import torch

from app.ai.rl_agent.agent import DQNAgent
from app.ai.rl_agent.envoirment import ChessEnvironment


@pytest.mark.parametrize("episodes", [2])
def test_rl_training_and_checkpoint(tmp_path, episodes):
    env = ChessEnvironment()
    state_size = env.state_size
    action_size = env.action_size

    agent = DQNAgent(state_size, action_size)

    # учим всего пару партий (smoke test)
    for _ in range(episodes):
        state = env.reset()
        done = False
        while not done:
            legal_moves = env.get_legal_moves()
            action = agent.act(
                state, legal_moves, epsilon=0.1
            )  # ✅ добавили legal_moves и epsilon
            next_state, reward, done = env.step(action)
            agent.remember(state, action, reward, next_state, done)
            agent.replay()
            state = next_state

    # сохраняем и проверяем, что файл есть
    checkpoint = tmp_path / "checkpoint.pt"
    torch.save(agent.model.state_dict(), checkpoint)
    assert checkpoint.exists()

    # грузим обратно — веса совпадают по размеру
    model_state = torch.load(checkpoint)
    agent.model.load_state_dict(model_state)

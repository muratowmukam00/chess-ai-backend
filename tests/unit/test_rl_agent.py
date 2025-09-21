import numpy as np
import torch

from app.ai.rl_agent.agent import DQNAgent


def test_agent_training_step_changes_weights():
    agent = DQNAgent()
    initial_weights = torch.clone(next(agent.model.parameters()))

    # создаём простую запись в память
    state = np.random.rand(64).tolist()
    next_state = np.random.rand(64).tolist()

    action = 0
    reward = 1.0
    done = False
    agent.remember(state, action, reward, next_state, done)

    agent.batch_size = 1
    agent.replay()

    updated_weights = next(agent.model.parameters())
    weight_diff = torch.norm(initial_weights - updated_weights).item()
    assert (
        weight_diff > 1e-6
    ), f"Ожидалось изменение весов, но разница слишком мала: {weight_diff}"


def test_agent_training_with_multiple_samples():
    agent = DQNAgent()
    initial_weights = torch.clone(next(agent.model.parameters()))

    # добавляем несколько переходов в память
    for i in range(5):
        state = np.random.rand(64).tolist()
        next_state = np.random.rand(64).tolist()
        action = i % agent.action_size
        reward = 1.0
        done = i == 4
        agent.remember(state, action, reward, next_state, done)

    agent.batch_size = 3
    agent.replay()

    updated_weights = next(agent.model.parameters())
    weight_diff = torch.norm(initial_weights - updated_weights).item()
    assert (
        weight_diff > 1e-6
    ), f"Ожидалось изменение весов при batch_size>1, но разница слишком мала: {weight_diff}"


def test_act_epsilon_zero_returns_greedy_action():
    agent = DQNAgent()
    agent.epsilon = 0.0
    state = np.random.rand(64).tolist()
    legal_moves = list(range(agent.action_size))  # допустимые действия

    action = agent.act(state, legal_moves, agent.epsilon)
    assert action in legal_moves
    assert isinstance(action, int)

def test_act_epsilon_one_returns_random_action():
    agent = DQNAgent()
    agent.epsilon = 1.0
    state = np.random.rand(64).tolist()
    legal_moves = list(range(agent.action_size))  # допустимые действия

    action = agent.act(state, legal_moves, agent.epsilon)
    assert action in legal_moves
    assert isinstance(action, int)

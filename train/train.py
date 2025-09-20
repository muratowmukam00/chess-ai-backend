import os

import chess
from torch.utils.tensorboard import SummaryWriter
from tqdm import trange

from app.ai.rl_agent.agent import DQNAgent
from app.ai.rl_agent.envoirment import ChessEnvironment

# создаём папку для моделей
CHECKPOINT_DIR = "artifacts/models"
os.makedirs(CHECKPOINT_DIR, exist_ok=True)

# создаём окружение и агента
env = ChessEnvironment()
agent = DQNAgent()

# TensorBoard writer
writer = SummaryWriter("artifacts/runs/chess_dqn")

EPISODES = 1000  # количество партий для тренировки
MAX_MOVES = 200  # ограничим длину партии, чтобы не зависнуть

for e in trange(EPISODES):
    state = env.reset()
    done = False
    move_count = 0
    episode_reward = 0  # <<< NEW — чтобы суммировать награды

    while not done and move_count < MAX_MOVES:
        legal_moves = list(env.board.legal_moves)

        # Агент выбирает действие
        action = agent.act(state, legal_moves)

        # Индекс действия
        action_idx = action.from_square * 64 + action.to_square

        # Обратно преобразуем индекс в ход
        from_square = action_idx // 64
        to_square = action_idx % 64
        move = chess.Move(from_square, to_square)

        if move not in legal_moves:
            # fallback: случайный ход
            move = legal_moves[0]

        # применяем действие
        next_state, reward, done = env.step(move)

        # запоминаем опыт
        agent.remember(state, action_idx, reward, next_state, done)

        state = next_state
        move_count += 1
        episode_reward += reward  # <<< NEW

    agent.replay()

    # логируем метрики в TensorBoard
    writer.add_scalar("train/epsilon", agent.epsilon, e)
    writer.add_scalar("train/reward", episode_reward, e)

    # каждые 500 эпизодов сохраняем чекпоинт
    if (e + 1) % 500 == 0:
        ckpt_path = f"{CHECKPOINT_DIR}/checkpoint_{e+1}.pt"
        agent.save(ckpt_path)
        print(f"\nCheckpoint saved: {ckpt_path}")

# сохраняем финальную модель
final_path = f"{CHECKPOINT_DIR}/final_model.pt"
agent.save(final_path)
print(f"\nFinal model saved: {final_path}")

writer.close()  # <<< не забываем закрыть

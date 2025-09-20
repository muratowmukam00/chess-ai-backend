# train/train.py
from torch.utils.tensorboard import SummaryWriter
from tqdm import trange

from app.ai.rl_agent.agent import DQNAgent
from app.ai.rl_agent.envoirment import ChessEnvironment

# создаём окружение и агента
env = ChessEnvironment()
agent = DQNAgent()

# TensorBoard writer
writer = SummaryWriter("runs/chess_dqn")

EPISODES = 1000  # количество партий для тренировки
MAX_MOVES = 200  # ограничим длину партии, чтобы не зависала

for e in trange(EPISODES):
    state = env.reset()
    done = False
    move_count = 0
    episode_reward = 0  # суммарная награда за партию

    while not done and move_count < MAX_MOVES:
        legal_moves = list(env.board.legal_moves)
        action = agent.act(state, legal_moves)

        # применяем действие
        next_state, reward, done = env.step(action)

        # запоминаем опыт
        action_idx = action.from_square * 64 + action.to_square
        agent.remember(state, action_idx, reward, next_state, done)

        # обучаем сеть на батче
        agent.replay()

        # обновляем состояние
        state = next_state
        move_count += 1
        episode_reward += reward

    # логгирование в TensorBoard
    writer.add_scalar("epsilon", agent.epsilon, e)
    writer.add_scalar("reward", episode_reward, e)

    # каждые 100 эпизодов можно печатать результат
    if (e + 1) % 100 == 0:
        print(
            f"Episode {e+1}/{EPISODES} — epsilon: {agent.epsilon:.3f}, reward: {episode_reward:.2f}"
        )

    # каждые 500 эпизодов сохраняем модель
    if (e + 1) % 500 == 0:
        agent.save(f"checkpoints/model_{e+1}.pt")

writer.close()

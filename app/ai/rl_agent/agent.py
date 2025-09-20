import random
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import chess

# Нейросеть для оценки Q(s, a)
class QNetwork(nn.Module):
    def __init__(self, input_size=64, hidden_size=128, output_size=4672):
        """
        input_size = размер состояния (64 клетки доски)
        hidden_size = скрытые нейроны
        output_size = количество возможных ходов (в chess около 4672)
        """
        super(QNetwork, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.fc3 = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        return self.fc3(x)


class DQNAgent:
    def __init__(self, state_size=64, action_size=4672, lr=0.001, gamma=0.99, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.1):
        self.state_size = state_size
        self.action_size = action_size
        self.gamma = gamma  # коэффициент дисконтирования
        self.epsilon = epsilon  # начальная вероятность случайного выбора
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min

        self.memory = []  # опыт для обучения
        self.batch_size = 64

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = QNetwork(state_size, 128, action_size).to(self.device)
        self.optimizer = optim.Adam(self.model.parameters(), lr=lr)
        self.loss_fn = nn.MSELoss()

    def act(self, state, legal_moves):
        """Выбираем действие: случайное или через нейросеть"""
        if np.random.rand() <= self.epsilon:
            return random.choice(legal_moves)  # случайный ход
        else:
            state = torch.FloatTensor(state).unsqueeze(0).to(self.device)
            q_values = self.model(state)
            q_values = q_values.detach().cpu().numpy()[0]

            # фильтруем только легальные ходы
            legal_indices = [move.from_square * 64 + move.to_square for move in legal_moves]
            best_move_idx = max(legal_indices, key=lambda idx: q_values[idx])
            from_sq, to_sq = divmod(best_move_idx, 64)
            return chess.Move(from_sq, to_sq)

    def remember(self, state, action, reward, next_state, done):
        """Сохраняем опыт в память"""
        self.memory.append((state, action, reward, next_state, done))
        if len(self.memory) > 50000:  # ограничим память
            self.memory.pop(0)

    def replay(self):
        """Обучение на батче из памяти"""
        if len(self.memory) < self.batch_size:
            return

        minibatch = random.sample(self.memory, self.batch_size)

        for state, action, reward, next_state, done in minibatch:
            state = torch.FloatTensor(state).to(self.device)
            next_state = torch.FloatTensor(next_state).to(self.device)

            target = reward
            if not done:
                target += self.gamma * torch.max(self.model(next_state)).item()

            q_values = self.model(state)
            target_f = q_values.clone().detach()
            target_f[action] = target

            self.optimizer.zero_grad()
            loss = self.loss_fn(q_values, target_f)
            loss.backward()
            self.optimizer.step()

        # уменьшаем ε (вероятность случайного выбора)
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

import random

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim


class QNetwork(nn.Module):
    def __init__(self, input_size, hidden_size, output_size):
        super().__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.fc3 = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        return self.fc3(x)


class DQNAgent:
    def __init__(
        self, state_size=64, action_size=4096, lr=0.001, gamma=0.99, device=None
    ):
        self.state_size = state_size
        self.action_size = action_size
        self.gamma = gamma

        self.memory = []
        self.batch_size = 64

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = QNetwork(
            input_size=self.state_size, hidden_size=128, output_size=self.action_size
        ).to(self.device)
        self.optimizer = optim.Adam(self.model.parameters(), lr=lr)
        self.loss_fn = nn.MSELoss()

    def act(self, state, legal_moves, epsilon: float):
        if np.random.rand() <= epsilon:
            return random.choice(legal_moves)
        else:
            state = torch.FloatTensor(state).unsqueeze(0).to(self.device)
            q_values = self.model(state).detach().cpu().numpy()[0]
            return max(legal_moves, key=lambda idx: q_values[idx])

    def remember(
        self, state, action_idx, reward, next_state, done, next_legal_moves=None
    ):
        self.memory.append(
            (state, action_idx, reward, next_state, done, next_legal_moves)
        )
        if len(self.memory) > 50000:
            self.memory.pop(0)

    def replay(self):
        if len(self.memory) < self.batch_size:
            return

        minibatch = random.sample(self.memory, self.batch_size)

        states = torch.from_numpy(
            np.array([m[0] for m in minibatch], dtype=np.float32)
        ).to(self.device)
        actions = (
            torch.LongTensor([m[1] for m in minibatch]).unsqueeze(1).to(self.device)
        )
        rewards = torch.from_numpy(
            np.array([m[2] for m in minibatch], dtype=np.float32)
        ).to(self.device)
        next_states = torch.from_numpy(
            np.array([m[3] for m in minibatch], dtype=np.float32)
        ).to(self.device)
        dones = torch.from_numpy(
            np.array([m[4] for m in minibatch], dtype=np.float32)
        ).to(self.device)
        next_legal_moves_list = [m[5] for m in minibatch]

        q_values = self.model(states).gather(1, actions)

        next_q_values_all = self.model(next_states).detach().cpu().numpy()
        max_next_q_values = []
        for i, legal_moves in enumerate(next_legal_moves_list):
            if dones[i] or not legal_moves:
                max_next_q_values.append(0.0)
            else:
                max_next_q_values.append(
                    max(next_q_values_all[i][idx] for idx in legal_moves)
                )
        max_next_q_values = torch.from_numpy(
            np.array(max_next_q_values, dtype=np.float32)
        ).to(self.device)

        targets = rewards + (1 - dones) * self.gamma * max_next_q_values
        loss = self.loss_fn(q_values.squeeze(), targets.squeeze())
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

    def save(self, filepath):
        torch.save(
            {
                "model_state": self.model.state_dict(),
                "optimizer_state": self.optimizer.state_dict(),
            },
            filepath,
        )

    def load(self, filepath):
        checkpoint = torch.load(filepath, map_location=self.device)
        self.model.load_state_dict(checkpoint["model_state"])
        self.optimizer.load_state_dict(checkpoint["optimizer_state"])
        self.model.to(self.device)
        print(f"Модель загружена из {filepath}")

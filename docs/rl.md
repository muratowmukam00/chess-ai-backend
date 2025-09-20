# Reinforcement Learning (RL) Module

## Overview
This module implements reinforcement learning agents for chess AI.  
Currently available agents:
- **RandomAgent** – baseline with random moves.
- **MinimaxAgent** – classical search with alpha-beta pruning.
- **DQNAgent** – deep Q-learning agent (work in progress).

## Project Structure
```
app/ai/rl_agent/   # RL agent code (agent, environment, utils)
train/             # Training and test scripts
docs/rl.md         # This document
```

## Training
Run training with:
```bash
python -m train.train
```

Check test run with:
```bash
python -m train.test_run
```

## Artifacts
- Model checkpoints: `checkpoints/`
- Logs: `train_logs/`
- TensorBoard (optional): `runs/`

## Next Steps
- Add replay buffer for DQN
- Implement target network
- Improve reward shaping
- Benchmark vs. MinimaxAgent

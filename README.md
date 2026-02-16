# My Projects

Repository containing projects for automating student group management.

## Projects

### 1. [Telegram Bot for Group Administrators](./telegram-bot/)

Telegram bot for automatically forwarding teacher emails to group topics.

**Quick Start:**
```bash
cd telegram-bot
pip install -r requirements.txt
# Create .env file with BotFather token
python bot.py
```

[Full Documentation →](./telegram-bot/README.md)

---

### 2. [Queue Assignment Algorithm](./очередь/)

Automatic student queue assignment based on priorities using Hungarian algorithm (Kuhn-Munkres).

**Quick Start:**
```bash
cd очередь
g++ -std=c++11 -o queue main.cpp
./queue
```

[Full Documentation →](./очередь/README.md)

---

## Repository Structure

```
MyProjects/
├── telegram-bot/
│   ├── bot.py
│   ├── requirements.txt
│   └── README.md
├── очередь/
│   ├── main.cpp
│   ├── stdin.txt
│   └── README.md
└── README.md
```

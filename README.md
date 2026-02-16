# My Projects

Repository containing projects for automating student group management and medical calculations.

## Projects

### 1. [Pediatric Dosage Calculator](./MedProjects/)

Python program for calculating paracetamol dosages for children based on weight and age. Includes dosage calculation, validation, warnings, and visualization of age-weight norms.

**Quick Start:**
```bash
cd MedProjects
./install_dependencies.sh
python3 main.py
```

[Full Documentation →](./MedProjects/README.md)

---

### 2. [Telegram Bot for Group Administrators](./telegram-bot/)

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

### 3. [Queue Assignment Algorithm](./очередь/)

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
├── MedProjects/
│   ├── main.py
│   ├── dosage_calculator.py
│   ├── medications_data.py
│   ├── visualization.py
│   ├── test_data.py
│   ├── requirements.txt
│   └── README.md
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

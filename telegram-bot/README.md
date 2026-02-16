# Telegram Bot for Group Administrators

Telegram bot for automatically forwarding teacher emails to group topics.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Token

Create `.env` file:

```
TELEGRAM_TOKEN=your_botfather_token
```

Get token from [@BotFather](https://t.me/BotFather) in Telegram.

### 3. Run Bot

```bash
python bot.py
```

## Setup

1. Add bot to Telegram group as administrator
2. Enable Topics in group settings
3. Send `/setup` command in group
4. Configure email and Gmail App Password
5. Create topics using `/topic_name` command from within each topic

## Commands

| Command | Description |
|---------|-------------|
| `/setup` | Configure group (email and password) |
| `/topic_name` | Add topic (send from within the topic) |
| `/add_rule email@example.com Topic_Name` | Add forwarding rule |
| `/rules` | Show all rules |
| `/status` | Show bot status |
| `/help` | Show help |

## How It Works

- **Known teacher**: Email automatically forwarded to assigned topic
- **New teacher**: Bot asks which topic to use, then saves the rule

## Requirements

- Python 3.8+
- Gmail App Password (requires 2FA enabled)
- Bot must be group administrator
- Topics must be enabled in group

## Project Structure

```
telegram-bot/
├── bot.py              # Main bot code
├── bot.db              # Database (auto-created)
├── .env                # Bot token (create yourself)
├── requirements.txt    # Python dependencies
└── README.md
```

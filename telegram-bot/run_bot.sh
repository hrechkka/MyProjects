#!/bin/bash
# Скрипт для запуска бота с правильным виртуальным окружением

cd "$(dirname "$0")"
source venv/bin/activate
python bot.py




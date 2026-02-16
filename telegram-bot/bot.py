#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram-бот для старост: автоматическая пересылка писем в темы группы
Нулевая настройка кода - всё через Telegram-команды
"""

import os
import sqlite3
import imaplib
import email
import base64
import ssl
import threading 
import time
import logging
import asyncio
import html
from io import BytesIO
from datetime import datetime
from email.header import decode_header
from typing import Optional, Dict, List
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='[%(asctime)s] %(message)s',
    datefmt='%H:%M:%S',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Глобальные переменные
DB_NAME = 'bot.db'
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')

# Словарь для хранения состояний настройки групп
setup_states: Dict[int, Dict] = {}
# Словарь для ожидания ответов от старост
pending_questions: Dict[int, Dict] = {}
# Словарь для отслеживания времени последнего уведомления о отсутствии тем
last_no_topics_warning: Dict[int, float] = {}


class Database:
    """Класс для работы с базой данных SQLite"""
    
    def __init__(self, db_name: str):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Получить соединение с базой данных"""
        return sqlite3.connect(self.db_name, check_same_thread=False)
    
    def init_database(self):
        """Инициализация базы данных - создание таблиц"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Таблица groups
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS groups (
                chat_id INTEGER PRIMARY KEY,
                group_name TEXT NOT NULL,
                admin_user_id INTEGER NOT NULL,
                group_email TEXT NOT NULL,
                email_password TEXT NOT NULL,
                is_active INTEGER DEFAULT 1
            )
        ''')
        
        # Таблица topics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                thread_id INTEGER NOT NULL,
                topic_name TEXT NOT NULL,
                emoji TEXT DEFAULT '📝',
                UNIQUE(chat_id, thread_id),
                FOREIGN KEY (chat_id) REFERENCES groups(chat_id)
            )
        ''')
        
        # Таблица rules
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                teacher_email TEXT NOT NULL,
                teacher_name TEXT,
                assigned_thread_id INTEGER NOT NULL,
                auto_forward INTEGER DEFAULT 1,
                UNIQUE(chat_id, teacher_email),
                FOREIGN KEY (chat_id) REFERENCES groups(chat_id),
                FOREIGN KEY (assigned_thread_id) REFERENCES topics(thread_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("База данных инициализирована")
    
    def add_group(self, chat_id: int, group_name: str, admin_user_id: int, 
                  group_email: str, email_password: str):
        """Добавить новую группу"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Шифрование пароля (простое base64 для демонстрации)
        encoded_password = base64.b64encode(email_password.encode()).decode()
        
        cursor.execute('''
            INSERT OR REPLACE INTO groups 
            (chat_id, group_name, admin_user_id, group_email, email_password, is_active)
            VALUES (?, ?, ?, ?, ?, 1)
        ''', (chat_id, group_name, admin_user_id, group_email, encoded_password))
        
        conn.commit()
        conn.close()
    
    def get_group(self, chat_id: int) -> Optional[Dict]:
        """Получить информацию о группе"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM groups WHERE chat_id = ?', (chat_id,))
        row = cursor.fetchone() #кортеж 
        conn.close()
        
        if row:
            return {# создаем словарь из кортежа
                'chat_id': row[0],
                'group_name': row[1],
                'admin_user_id': row[2],
                'group_email': row[3],
                'email_password': base64.b64decode(row[4]).decode(),
                'is_active': row[5]
            }
        return None
    
    def get_all_active_groups(self) -> List[Dict]:
        """Получить все активные группы"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM groups WHERE is_active = 1')
        rows = cursor.fetchall()
        conn.close()
        
        groups = []
        for row in rows:
            groups.append({
                'chat_id': row[0],
                'group_name': row[1],
                'admin_user_id': row[2],
                'group_email': row[3],
                'email_password': base64.b64decode(row[4]).decode(),
                'is_active': row[5]
            })
        return groups
    
    def add_topic(self, chat_id: int, thread_id: int, topic_name: str, emoji: str = '📝'):
        """Добавить тему"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO topics (chat_id, thread_id, topic_name, emoji)
            VALUES (?, ?, ?, ?)
        ''', (chat_id, thread_id, topic_name, emoji))
        conn.commit()
        conn.close()
    
    def get_topics(self, chat_id: int) -> List[Dict]:
        """Получить все темы группы"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM topics WHERE chat_id = ?', (chat_id,))
        rows = cursor.fetchall()
        conn.close()
        
        topics = []
        for row in rows:
            topics.append({
                'id': row[0],
                'chat_id': row[1],
                'thread_id': row[2],
                'topic_name': row[3],
                'emoji': row[4]
            })
        return topics
    
    def get_topic_by_name(self, chat_id: int, topic_name: str) -> Optional[Dict]:
        """Получить тему по имени"""
        topics = self.get_topics(chat_id)
        topic_name_lower = topic_name.lower().strip()
        for topic in topics:
            if topic['topic_name'].lower() == topic_name_lower:
                return topic
        return None
    
    def add_rule(self, chat_id: int, teacher_email: str, assigned_thread_id: int,
                 teacher_name: str = None, auto_forward: int = 1):
        """Добавить правило пересылки"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO rules 
            (chat_id, teacher_email, teacher_name, assigned_thread_id, auto_forward)
            VALUES (?, ?, ?, ?, ?)
        ''', (chat_id, teacher_email, teacher_name, assigned_thread_id, auto_forward))
        conn.commit()
        conn.close()
    
    def get_rule(self, chat_id: int, teacher_email: str) -> Optional[Dict]:
        """Получить правило для преподавателя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM rules 
            WHERE chat_id = ? AND teacher_email = ?
        ''', (chat_id, teacher_email))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'chat_id': row[1],
                'teacher_email': row[2],
                'teacher_name': row[3],
                'assigned_thread_id': row[4],
                'auto_forward': row[5]
            }
        return None
    
    def get_all_rules(self, chat_id: int) -> List[Dict]:
        """Получить все правила группы"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM rules WHERE chat_id = ?', (chat_id,))
        rows = cursor.fetchall()
        conn.close()
        
        rules = []
        for row in rows:
            rules.append({
                'id': row[0],
                'chat_id': row[1],
                'teacher_email': row[2],
                'teacher_name': row[3],
                'assigned_thread_id': row[4],
                'auto_forward': row[5]
            })
        return rules


# Инициализация базы данных
db = Database(DB_NAME)


class EmailChecker:
    """Класс для проверки почты через IMAP"""
    
    @staticmethod
    def decode_mime_words(s):
        """Декодирование заголовков письма"""
        decoded_fragments = decode_header(s)
        decoded_str = ''
        for fragment, encoding in decoded_fragments:
            if isinstance(fragment, bytes):
                decoded_str += fragment.decode(encoding or 'utf-8', errors='ignore')
            else:
                decoded_str += fragment
        return decoded_str
    
    @staticmethod
    def get_email_body(msg):
        """Получить тело письма"""
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        break
                    except:
                        pass
        else:
            try:
                body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
            except:
                body = str(msg.get_payload())
        return body
    
    @staticmethod
    def check_email(group_info: Dict, application: Application, loop: asyncio.AbstractEventLoop):
        """Проверить почту для группы"""
        try:
            # Подключение к Gmail IMAP
            mail = imaplib.IMAP4_SSL('imap.gmail.com')
            mail.login(group_info['group_email'], group_info['email_password'])
            mail.select('INBOX')
            
            # Поиск непрочитанных писем
            status, messages = mail.search(None, 'UNSEEN')
            
            if status != 'OK' or not messages[0]:
                mail.close()
                mail.logout()
                return
            
            email_ids = messages[0].split()
            
            for email_id in email_ids:
                try:
                    status, msg_data = mail.fetch(email_id, '(RFC822)')
                    if status != 'OK':
                        continue
                    
                    email_body = msg_data[0][1]
                    msg = email.message_from_bytes(email_body)
                    
                    # Получение информации о письме
                    from_email = EmailChecker.decode_mime_words(msg.get('From', '')) 
                    subject = EmailChecker.decode_mime_words(msg.get('Subject', ''))
                    body = EmailChecker.get_email_body(msg)
                    
                    # Извлечение email адреса
                    email_address = from_email
                    if '<' in from_email and '>' in from_email:
                        email_address = from_email.split('<')[1].split('>')[0].strip()
                    else:
                        email_address = from_email.split()[0] if from_email else 'unknown@unknown.com'
                    
                    # Помечаем письмо как прочитанное
                    mail.store(email_id, '+FLAGS', '\\Seen')
                    
                    # Обработка письма через переданный event loop
                    try:
                        # Используем run_coroutine_threadsafe для вызова async функции из другого потока
                        # Получаем основной event loop приложения
                        main_loop = None
                        try:
                            # Пытаемся получить event loop из application
                            if hasattr(application, '_application') and hasattr(application._application, '_loop'):
                                main_loop = application._application._loop
                            elif hasattr(application, 'updater') and hasattr(application.updater, '_loop'):
                                main_loop = application.updater._loop
                        except:
                            pass
                        
                        if main_loop and main_loop.is_running():
                            # Используем run_coroutine_threadsafe если есть работающий loop
                            future = asyncio.run_coroutine_threadsafe(
                                process_incoming_email(
                                    application,
                                    group_info['chat_id'],
                                    email_address,
                                    from_email,
                                    subject,
                                    body,
                                    msg
                                ),
                                main_loop
                            )
                            # Ждем результат с таймаутом
                            future.result(timeout=30)
                        else:
                            # Если нет работающего loop, используем текущий
                            loop.run_until_complete(process_incoming_email(
                                application,
                                group_info['chat_id'],
                                email_address,
                                from_email,
                                subject,
                                body,
                                msg
                            ))
                    except Exception as e:
                        logger.error(f"Ошибка обработки письма: {e}")
                        import traceback
                        logger.error(traceback.format_exc())
                    
                except Exception as e:
                    logger.error(f"[{group_info['group_name']}] Ошибка обработки письма: {e}")
                    continue
            
            mail.close()
            mail.logout()
            
        except imaplib.IMAP4.error as e:
            error_msg = str(e)
            logger.error(f"[{group_info['group_name']}] Ошибка IMAP: {e}")
            # Если неверный пароль, уведомляем в группу
            if 'authentication failed' in error_msg.lower() or 'invalid credentials' in error_msg.lower():
                try:
                    main_loop = None
                    try:
                        if hasattr(application, '_application') and hasattr(application._application, '_loop'):
                            main_loop = application._application._loop
                        elif hasattr(application, 'updater') and hasattr(application.updater, '_loop'):
                            main_loop = application.updater._loop
                    except:
                        pass
                    
                    if main_loop and main_loop.is_running():
                        future = asyncio.run_coroutine_threadsafe(
                            application.bot.send_message(
                                chat_id=group_info['chat_id'],
                                text="❌ Неверный App Password. Используйте /setup для повторной настройки."
                            ),
                            main_loop
                        )
                        future.result(timeout=10)
                    else:
                        loop.run_until_complete(application.bot.send_message(
                            chat_id=group_info['chat_id'],
                            text="❌ Неверный App Password. Используйте /setup для повторной настройки."
                        ))
                except Exception as e:
                    logger.error(f"Ошибка отправки уведомления о неверном пароле: {e}")
        except Exception as e:
            logger.error(f"[{group_info['group_name']}] Ошибка проверки почты: {e}")


async def process_incoming_email(application: Application, chat_id: int, 
                                teacher_email: str, from_name: str, 
                                subject: str, body: str, msg):
    """Обработать входящее письмо"""
    group_info = db.get_group(chat_id)
    if not group_info:
        return
    
    logger.info(f"[{group_info['group_name']}] Получено письмо от: {teacher_email}")
    
    # Проверяем, есть ли правило для этого преподавателя
    rule = db.get_rule(chat_id, teacher_email)
    
    if rule:
        # Известный преподаватель - пересылаем автоматически
        thread_id = rule['assigned_thread_id']
        topic = next((t for t in db.get_topics(chat_id) if t['thread_id'] == thread_id), None)
        
        if topic:
            await send_email_to_topic(application, chat_id, thread_id, 
                                    teacher_email, from_name, subject, body, msg)
            logger.info(f"[{group_info['group_name']}] Найдено правило: {teacher_email} → отправлено в тему '{topic['topic_name']}'")
    else:
        # Новый преподаватель - спрашиваем старосту
        await ask_admin_about_email(application, chat_id, teacher_email, 
                                   from_name, subject, body, msg)


async def send_email_to_topic(application: Application, chat_id: int, thread_id: int,
                             teacher_email: str, from_name: str, subject: str, 
                             body: str, msg):
    """Отправить письмо в тему"""
    try:
        # Экранируем HTML символы для безопасной отправки
        safe_from_name = html.escape(from_name)
        safe_email = html.escape(teacher_email)
        safe_subject = html.escape(subject)
        safe_body = html.escape(body[:2000])  # Ограничение длины
        
        # Формируем сообщение
        message_text = f"📧 <b>От:</b> {safe_from_name}\n"
        message_text += f"📬 <b>Email:</b> {safe_email}\n"
        message_text += f"📋 <b>Тема:</b> {safe_subject}\n\n"
        message_text += f"{safe_body}"
        
        logger.info(f"Отправка письма в тему: chat_id={chat_id}, thread_id={thread_id}")
        
        # Отправляем в тему
        sent_message = await application.bot.send_message(
            chat_id=chat_id,
            message_thread_id=thread_id,
            text=message_text,
            parse_mode='HTML'
        )
        
        logger.info(f"✅ Письмо успешно отправлено в тему. Message ID: {sent_message.message_id}")
        
        # Обработка вложений (если есть)
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_disposition() == 'attachment':
                    filename = part.get_filename()
                    if filename:
                        file_data = part.get_payload(decode=True)
                        if file_data and len(file_data) < 50 * 1024 * 1024:  # < 50MB
                            try:
                                file_obj = BytesIO(file_data)
                                file_obj.name = filename
                                await application.bot.send_document(
                                    chat_id=chat_id,
                                    message_thread_id=thread_id,
                                    document=file_obj,
                                    filename=filename
                                )
                                logger.info(f"✅ Вложение '{filename}' отправлено")
                            except Exception as e:
                                logger.error(f"Ошибка отправки вложения '{filename}': {e}")
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"❌ Ошибка отправки в тему (chat_id={chat_id}, thread_id={thread_id}): {error_msg}")
        
        # Пытаемся отправить уведомление об ошибке в группу
        try:
            await application.bot.send_message(
                chat_id=chat_id,
                text=f"❌ Ошибка отправки письма в тему: {error_msg}\n\n"
                     f"Проверьте, что тема существует и бот имеет права отправлять сообщения."
            )
        except:
            pass


async def ask_admin_about_email(application: Application, chat_id: int,
                               teacher_email: str, from_name: str, subject: str,
                               body: str, msg):
    """Спросить старосту, куда отправить письмо"""
    group_info = db.get_group(chat_id)
    if not group_info:
        return
    
    topics = db.get_topics(chat_id)
    if not topics:
        # Отправляем уведомление не чаще раза в час
        current_time = time.time()
        last_warning_time = last_no_topics_warning.get(chat_id, 0)
        
        if current_time - last_warning_time > 3600:  # 1 час = 3600 секунд
            await application.bot.send_message(
                chat_id=chat_id,
                text="⚠️ Нет настроенных тем. Используйте /topic_название для создания темы.\n\n"
                     "📝 Зайдите в тему и отправьте команду /topic_название\n"
                     "Например: /topic_math или /topic_химия"
            )
            last_no_topics_warning[chat_id] = current_time
        
        # Логируем, но не спамим в чат
        logger.warning(f"[{group_info['group_name']}] Получено письмо, но нет настроенных тем")
        return
    
    # Формируем вопрос
    question_text = f"❓ <b>Получено новое письмо от преподавателя:</b> {teacher_email}\n\n"
    question_text += f"<b>Тема:</b> {subject}\n\n"
    question_text += f"<b>В какую тему отправить это письмо?</b>\n\n"
    
    # Создаем кнопки с темами
    keyboard = []
    # Используем индекс в pending_questions вместо передачи email в callback_data
    # (callback_data ограничен 64 байтами, поэтому используем упрощенный подход)
    for i, topic in enumerate(topics, 1):
        question_text += f"{i}. {topic['emoji']} {topic['topic_name']}\n"
        keyboard.append([InlineKeyboardButton(
            f"{i}. {topic['topic_name']}",
            callback_data=f"assign_{chat_id}_{topic['thread_id']}"
        )])
    
    question_text += "\nОтветьте номером, названием темы или нажмите кнопку."
    
    # Сохраняем информацию о письме для обработки ответа
    pending_questions[chat_id] = {
        'teacher_email': teacher_email,
        'from_name': from_name,
        'subject': subject,
        'body': body,
        'msg': msg,
        'topics': {t['topic_name'].lower(): t for t in topics}
    }
    
    await application.bot.send_message(
        chat_id=chat_id,
        text=question_text,
        parse_mode='HTML',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    
    logger.info(f"[{group_info['group_name']}] Спросил старосту: куда отправить?")


async def handle_topic_assignment(application: Application, chat_id: int,
                                 teacher_email: str, thread_id: int,
                                 from_name: str, subject: str, body: str, msg):
    """Обработать назначение темы для письма"""
    group_info = db.get_group(chat_id)
    group_name = group_info['group_name'] if group_info else f"Группа {chat_id}"
    
    logger.info(f"[{group_name}] Обработка назначения темы: email={teacher_email}, thread_id={thread_id}")
    
    # Сохраняем правило ПЕРЕД отправкой письма
    topic = next((t for t in db.get_topics(chat_id) if t['thread_id'] == thread_id), None)
    if not topic:
        logger.error(f"[{group_name}] Тема с thread_id={thread_id} не найдена!")
        try:
            await application.bot.send_message(
                chat_id=chat_id,
                text=f"❌ Ошибка: тема не найдена. Проверьте настройки тем."
            )
        except:
            pass
        return
    
    logger.info(f"[{group_name}] Найдена тема: '{topic['topic_name']}' (thread_id={thread_id})")
    
    # Отправляем письмо в тему
    try:
        await send_email_to_topic(application, chat_id, thread_id, 
                                 teacher_email, from_name, subject, body, msg)
        
        # Сохраняем правило после успешной отправки
        db.add_rule(chat_id, teacher_email, thread_id, from_name, 1)
        logger.info(f"[{group_name}] ✅ Письмо отправлено в тему '{topic['topic_name']}'")
        logger.info(f"[{group_name}] Правило сохранено: {teacher_email} → {topic['topic_name']}")
        
        # Отправляем подтверждение в основную группу
        await application.bot.send_message(
            chat_id=chat_id,
            text=f"✅ Письмо отправлено в тему '{topic['topic_name']}'. Правило сохранено автоматически."
        )
    except Exception as e:
        logger.error(f"[{group_name}] Ошибка при обработке письма: {e}")
        try:
            await application.bot.send_message(
                chat_id=chat_id,
                text=f"❌ Ошибка отправки письма в тему '{topic['topic_name']}': {str(e)}"
            )
        except:
            pass


# Команды бота
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    if update.message.chat.type == 'private':
        await update.message.reply_text(
            "👋 Привет! Я бот для старост.\n\n"
            "Добавьте меня в вашу учебную группу и используйте команду /setup для настройки."
        )
    else:
        await update.message.reply_text(
            "👋 Бот добавлен в группу!\n\n"
            "Используйте /setup для начала настройки."
        )


async def setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /setup"""
    if update.message.chat.type == 'private':
        await update.message.reply_text("Эта команда работает только в группах.")
        return
    
    chat_id = update.message.chat.id
    user_id = update.message.from_user.id
    
    # Проверяем, является ли пользователь администратором
    member = await context.bot.get_chat_member(chat_id, user_id)
    if member.status not in ['administrator', 'creator']:
        await update.message.reply_text("❌ Только администраторы группы могут настраивать бота.")
        return
    
    # Начинаем процесс настройки
    setup_states[chat_id] = {'step': 'email', 'admin_id': user_id}
    
    await update.message.reply_text(
        "🔧 <b>Настройка группы</b>\n\n"
        "📧 Введите email для этой группы (куда преподаватели будут писать письма):",
        parse_mode='HTML'
    )


async def handle_setup_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка сообщений во время настройки"""
    if update.message.chat.type == 'private':
        return
    
    chat_id = update.message.chat.id
    
    if chat_id not in setup_states:
        return
    
    state = setup_states[chat_id]
    text = update.message.text.strip()
    
    if state['step'] == 'email':
        # Сохраняем email и переходим к паролю
        setup_states[chat_id]['email'] = text
        setup_states[chat_id]['step'] = 'password'
        
        await update.message.reply_text(
            "🔐 Введите App Password от этого email (16 символов из настроек Google):"
        )
    
    elif state['step'] == 'password':
        # Сохраняем пароль и завершаем настройку
        email_address = setup_states[chat_id]['email']
        password = text
        
        # Сохраняем группу в базу данных
        group_name = update.message.chat.title or f"Группа {chat_id}"
        db.add_group(chat_id, group_name, state['admin_id'], email_address, password)
        
        # Очищаем состояние
        del setup_states[chat_id]
        
        await update.message.reply_text(
            "✅ <b>Настройка завершена!</b>\n\n"
            "🎯 Теперь создайте темы в этой группе (Химия, Математика, Физика...)\n\n"
            "📝 Для каждой темы: зайдите в тему и отправьте команду /topic_название\n"
            "Например: /topic_химия",
            parse_mode='HTML'
        )
        
        logger.info(f"[{group_name}] Группа настроена: {email_address}")


async def topic_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /topic_название"""
    if update.message.chat.type == 'private':
        await update.message.reply_text("Эта команда работает только в группах.")
        return
    
    chat_id = update.message.chat.id
    thread_id = update.message.message_thread_id
    
    if not thread_id:
        await update.message.reply_text(
            "❌ Эта команда должна быть отправлена из темы!\n\n"
            "Зайдите в нужную тему и отправьте команду оттуда."
        )
        return
    
    # Извлекаем название темы из команды
    command_text = update.message.text
    if not command_text.startswith('/topic_'):
        await update.message.reply_text("❌ Неверный формат команды. Используйте: /topic_название")
        return
    
    topic_name = command_text[7:].strip()  # Убираем '/topic_'
    
    if not topic_name:
        await update.message.reply_text("❌ Укажите название темы: /topic_название")
        return
    
    # Определяем emoji по названию (простая логика)
    emoji_map = {
        # Русские названия
        'химия': '🧪', 'математика': '📐', 'физика': '⚛️',
        'информатика': '💻', 'английский': '🇬🇧', 'русский': '📚',
        'история': '📜', 'биология': '🔬', 'география': '🌍',
        # Английские названия
        'chemistry': '🧪', 'math': '📐', 'mathematics': '📐', 'physics': '⚛️',
        'informatics': '💻', 'computer science': '💻', 'cs': '💻',
        'english': '🇬🇧', 'russian': '📚', 'history': '📜',
        'biology': '🔬', 'geography': '🌍'
    }
    emoji = emoji_map.get(topic_name.lower(), '📝')
    
    # Сохраняем тему
    db.add_topic(chat_id, thread_id, topic_name, emoji)
    
    group_info = db.get_group(chat_id)
    group_name = group_info['group_name'] if group_info else f"Группа {chat_id}"
    
    logger.info(f"[{group_name}] Добавлена тема: '{topic_name}' {emoji} (chat_id={chat_id}, thread_id={thread_id})")
    
    await update.message.reply_text(
        f"✅ Тема '{topic_name}' {emoji} добавлена!\n\n"
        f"Теперь письма можно отправлять в эту тему.\n"
        f"📊 ID темы: {thread_id}"
    )


async def add_rule_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /add_rule"""
    if update.message.chat.type == 'private':
        await update.message.reply_text("Эта команда работает только в группах.")
        return
    
    chat_id = update.message.chat.id
    
    if len(context.args) < 2:
        await update.message.reply_text(
            "❌ Неверный формат команды.\n\n"
            "Использование: /add_rule email@example.com Название_темы\n\n"
            "Пример: /add_rule chem@univ.ru Химия"
        )
        return
    
    teacher_email = context.args[0]
    topic_name = ' '.join(context.args[1:])
    
    # Находим тему
    topic = db.get_topic_by_name(chat_id, topic_name)
    if not topic:
        await update.message.reply_text(
            f"❌ Тема '{topic_name}' не найдена.\n\n"
            "Используйте /topic_название для создания темы."
        )
        return
    
    # Сохраняем правило
    db.add_rule(chat_id, teacher_email, topic['thread_id'], None, 1)
    
    group_info = db.get_group(chat_id)
    group_name = group_info['group_name'] if group_info else f"Группа {chat_id}"
    
    await update.message.reply_text(
        f"✅ Правило добавлено:\n"
        f"{teacher_email} → {topic['emoji']} {topic['topic_name']}"
    )
    
    logger.info(f"[{group_name}] Правило добавлено: {teacher_email} → {topic_name}")


async def rules_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /rules"""
    if update.message.chat.type == 'private':
        await update.message.reply_text("Эта команда работает только в группах.")
        return
    
    chat_id = update.message.chat.id
    rules = db.get_all_rules(chat_id)
    topics = {t['thread_id']: t for t in db.get_topics(chat_id)}
    
    if not rules:
        await update.message.reply_text("📋 Правил пока нет.")
        return
    
    text = "📋 <b>Правила пересылки:</b>\n\n"
    for rule in rules:
        topic = topics.get(rule['assigned_thread_id'])
        if topic:
            text += f"• {rule['teacher_email']} → {topic['emoji']} {topic['topic_name']}\n"
    
    await update.message.reply_text(text, parse_mode='HTML')


async def test_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /test"""
    if update.message.chat.type == 'private':
        await update.message.reply_text("Эта команда работает только в группах.")
        return
    
    chat_id = update.message.chat.id
    topics = db.get_topics(chat_id)
    
    if not topics:
        await update.message.reply_text("❌ Нет настроенных тем.")
        return
    
    import random
    topic = random.choice(topics)
    
    await context.bot.send_message(
        chat_id=chat_id,
        message_thread_id=topic['thread_id'],
        text=f"🧪 <b>Тестовое сообщение</b>\n\nЭто тестовое сообщение в тему '{topic['topic_name']}' {topic['emoji']}",
        parse_mode='HTML'
    )
    
    await update.message.reply_text(f"✅ Тестовое сообщение отправлено в тему '{topic['topic_name']}'")


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /status"""
    if update.message.chat.type == 'private':
        await update.message.reply_text("Эта команда работает только в группах.")
        return
    
    chat_id = update.message.chat.id
    group_info = db.get_group(chat_id)
    
    if not group_info:
        await update.message.reply_text("❌ Группа не настроена. Используйте /setup")
        return
    
    topics = db.get_topics(chat_id)
    rules = db.get_all_rules(chat_id)
    
    text = f"📊 <b>Статус бота для группы:</b> {group_info['group_name']}\n\n"
    text += f"📧 Email: {group_info['group_email']}\n"
    text += f"📝 Тем: {len(topics)}\n"
    text += f"📋 Правил: {len(rules)}\n"
    text += f"✅ Статус: {'Активна' if group_info['is_active'] else 'Неактивна'}"
    
    await update.message.reply_text(text, parse_mode='HTML')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
📖 <b>Справка по командам:</b>

/setup - Начать настройку группы (запросит email и пароль)

/topic_название - Добавить тему (отправляется ИЗ самой темы!)
   Пример: /topic_химия

/add_rule email@example.com Название_темы - Быстро добавить правило
   Пример: /add_rule chem@univ.ru Химия

/rules - Показать все правила для этой группы

/test - Отправить тестовое сообщение в случайную тему

/status - Показать статус бота для этой группы

/help - Показать эту справку
"""
    await update.message.reply_text(help_text, parse_mode='HTML')


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик обычных сообщений"""
    if update.message.chat.type == 'private':
        return
    
    chat_id = update.message.chat.id
    
    # Пропускаем сообщения, если идет процесс настройки (handle_setup_message обработает)
    if chat_id in setup_states:
        return
    
    text = update.message.text.strip()
    
    # Проверяем, есть ли ожидающий вопрос
    if chat_id in pending_questions:
        question_data = pending_questions[chat_id]
        topics = question_data['topics']
        
        # Пытаемся найти тему по номеру или названию
        topic = None
        
        # Проверка по номеру
        try:
            topic_num = int(text)
            topic_list = list(topics.values())
            if 1 <= topic_num <= len(topic_list):
                topic = topic_list[topic_num - 1]
        except ValueError:
            pass
        
        # Проверка по названию
        if not topic:
            text_lower = text.lower()
            for topic_name, topic_data in topics.items():
                if topic_name in text_lower or text_lower in topic_name:
                    topic = topic_data
                    break
        
        if topic:
            # Нашли тему - обрабатываем
            await handle_topic_assignment(
                context.application,
                chat_id,
                question_data['teacher_email'],
                topic['thread_id'],
                question_data['from_name'],
                question_data['subject'],
                question_data['body'],
                question_data['msg']
            )
            
            # Удаляем ожидающий вопрос
            del pending_questions[chat_id]
        else:
            await update.message.reply_text(
                "❌ Тема не найдена. Пожалуйста, укажите номер или название темы."
            )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик callback-кнопок"""
    query = update.callback_query
    
    try:
        # Пытаемся ответить на callback, но не критично если он устарел
        await query.answer()
    except Exception as e:
        # Игнорируем ошибки устаревших callback queries
        logger.warning(f"Callback query устарел или недействителен: {e}")
        # Продолжаем обработку, даже если callback устарел
    
    data = query.data
    if data.startswith('assign_'):
        parts = data.split('_')
        if len(parts) == 3:
            chat_id = int(parts[1])
            thread_id = int(parts[2])
            
            if chat_id in pending_questions:
                question_data = pending_questions[chat_id]
                
                # Обновляем сообщение с вопросом, чтобы показать, что обрабатывается
                try:
                    await query.edit_message_text(
                        "⏳ Обработка письма...",
                        reply_markup=None
                    )
                except:
                    # Если не удалось обновить сообщение, продолжаем
                    pass
                
                await handle_topic_assignment(
                    context.application,
                    chat_id,
                    question_data['teacher_email'],
                    thread_id,
                    question_data['from_name'],
                    question_data['subject'],
                    question_data['body'],
                    question_data['msg']
                )
                
                del pending_questions[chat_id]
            else:
                # Если вопроса уже нет в памяти, сообщаем пользователю
                try:
                    await query.edit_message_text(
                        "⚠️ Это письмо уже обработано или устарело.\n\n"
                        "Новые письма будут обработаны автоматически.",
                        reply_markup=None
                    )
                except:
                    pass


def email_checker_loop(application: Application):
    """Основной цикл проверки почты"""
    # Создаем отдельный event loop для этого потока
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    while True:
        try:
            groups = db.get_all_active_groups()
            for group in groups:
                try:
                    EmailChecker.check_email(group, application, loop)
                except Exception as e:
                    logger.error(f"[{group['group_name']}] Ошибка проверки почты: {e}")
            
            time.sleep(60)  # Проверка каждую минуту
            
        except Exception as e:
            logger.error(f"Критическая ошибка в цикле проверки почты: {e}")
            time.sleep(60)


def main():
    """Главная функция"""
    if not TELEGRAM_TOKEN:
        logger.error("❌ TELEGRAM_TOKEN не найден в .env файле!")
        return
    
    # Создаем приложение
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("setup", setup))
    application.add_handler(CommandHandler("add_rule", add_rule_command))
    application.add_handler(CommandHandler("rules", rules_command))
    application.add_handler(CommandHandler("test", test_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # Обработчик команды /topic_*
    application.add_handler(MessageHandler(filters.Regex(r'^/topic_'), topic_command))
    
    # Обработчик callback-кнопок
    application.add_handler(CallbackQueryHandler(handle_callback))
    
    # Обработчик обычных сообщений (для настройки и ответов)
    # ВАЖНО: handle_setup_message должен быть ПЕРЕД handle_message
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_setup_message))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Запускаем проверку почты в отдельном потоке
    email_thread = threading.Thread(
        target=email_checker_loop,
        args=(application,),
        daemon=True
    )
    email_thread.start()
    
    # Запускаем бота
    logger.info("Бот запущен. Токен загружен.")
    logger.info("Добавьте бота в группу и напишите /setup")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()


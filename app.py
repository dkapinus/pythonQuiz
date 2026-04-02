import requests
import hashlib
import os
import random
from datetime import datetime, timedelta
from flask import Flask, request, render_template_string, redirect, url_for, session, flash, get_flashed_messages
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text, func

app = Flask(__name__)
app.secret_key = "2026"

# ==================== НАСТРОЙКА БАЗЫ ДАННЫХ ====================

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'quiz_app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Токен погоды
OPENWEATHER_API_KEY = "4713940abe4657f3e63ba2082e349081"


# ==================== МОДЕЛИ ДАННЫХ ====================

class User(db.Model):
    """Модель пользователя"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    display_name = db.Column(db.String(80), nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    attempts = db.relationship('QuizAttempt', backref='user', lazy=True, cascade='all, delete-orphan')

    def check_password(self, password):
        return self.password_hash == hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'display_name': self.display_name
        }


class QuizAttempt(db.Model):
    """Модель попытки прохождения викторины"""
    __tablename__ = 'quiz_attempts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    questions_answered = db.Column(db.Integer, default=0)
    date = db.Column(db.DateTime, default=datetime.now)


# ==================== ВОПРОСЫ ПРО ИСКУССТВЕННЫЙ ИНТЕЛЛЕКТ В PYTHON ====================

QUIZ_QUESTIONS = [
    {
        "id": 1,
        "question": "Какая библиотека Python является основной для работы с нейронными сетями?",
        "options": ["Pandas", "TensorFlow / PyTorch", "Matplotlib", "Requests"],
        "correct": 1
    },
    {
        "id": 2,
        "question": "Что такое scikit-learn?",
        "options": ["Библиотека для глубокого обучения", "Библиотека для классического машинного обучения",
                    "Фреймворк для веб-разработки", "База данных для AI"],
        "correct": 1
    },
    {
        "id": 3,
        "question": "Какой тип обучения используется, когда модель обучается на размеченных данных?",
        "options": ["Обучение с учителем", "Обучение без учителя", "Обучение с подкреплением", "Глубокое обучение"],
        "correct": 0
    },
    {
        "id": 4,
        "question": "Что делает функция train_test_split() в scikit-learn?",
        "options": ["Разделяет данные на обучающую и тестовую выборки", "Обучает нейронную сеть",
                    "Визуализирует данные", "Нормализует данные"],
        "correct": 0
    },
    {
        "id": 5,
        "question": "Какая библиотека используется для численных вычислений в Python AI?",
        "options": ["NumPy", "Pandas", "Matplotlib", "Seaborn"],
        "correct": 0
    },
    {
        "id": 6,
        "question": "Что такое PyTorch?",
        "options": ["Библиотека для работы с базами данных", "Фреймворк для глубокого обучения от Facebook",
                    "Система контроля версий", "Веб-фреймворк"],
        "correct": 1
    },
    {
        "id": 7,
        "question": "Какой алгоритм используется для классификации текстов?",
        "options": ["Линейная регрессия", "Наивный Байес", "K-средних", "Градиентный спуск"],
        "correct": 1
    },
    {
        "id": 8,
        "question": "Что такое предобученная модель (pre-trained model)?",
        "options": ["Модель, обученная с нуля", "Модель, уже обученная на больших данных", "Модель без обучения",
                    "Модель для предсказания погоды"],
        "correct": 1
    },
    {
        "id": 9,
        "question": "Какой метод используется для визуализации данных в Python?",
        "options": ["Matplotlib / Seaborn", "NumPy", "Pandas", "TensorFlow"],
        "correct": 0
    },
    {
        "id": 10,
        "question": "Что такое Keras?",
        "options": ["Высокоуровневый API для нейросетей", "База данных", "Серверное приложение", "Система логирования"],
        "correct": 0
    },
    {
        "id": 11,
        "question": "Какой алгоритм используется для кластеризации данных?",
        "options": ["Линейная регрессия", "Логистическая регрессия", "K-средних (K-means)", "Случайный лес"],
        "correct": 2
    },
    {
        "id": 12,
        "question": "Что такое NLP в контексте AI?",
        "options": ["Natural Language Processing", "Neural Learning Protocol", "Network Layer Protocol",
                    "Non-Linear Programming"],
        "correct": 0
    },
    {
        "id": 13,
        "question": "Какая библиотека используется для обработки изображений?",
        "options": ["OpenCV", "NumPy", "Pandas", "Requests"],
        "correct": 0
    },
    {
        "id": 14,
        "question": "Что такое градиентный спуск?",
        "options": ["Метод оптимизации для обучения моделей", "Тип нейронной сети", "База данных",
                    "Язык программирования"],
        "correct": 0
    },
    {
        "id": 15,
        "question": "Какой активационной функцией чаще всего пользуются в скрытых слоях нейросетей?",
        "options": ["Sigmoid", "Tanh", "ReLU", "Softmax"],
        "correct": 2
    },
    {
        "id": 16,
        "question": "Что такое трансформеры (Transformers) в AI?",
        "options": ["Архитектура нейросетей для последовательностей", "Тип базы данных", "Система трансформации данных",
                    "Библиотека для графики"],
        "correct": 0
    },
    {
        "id": 17,
        "question": "Какая библиотека от Hugging Face популярна для работы с трансформерами?",
        "options": ["Transformers", "Torch", "TensorFlow", "Scikit-learn"],
        "correct": 0
    },
    {
        "id": 18,
        "question": "Что такое переобучение (overfitting)?",
        "options": ["Модель слишком хорошо запомнила обучающие данные", "Модель не обучилась",
                    "Модель работает медленно", "Ошибка в коде"],
        "correct": 0
    },
    {
        "id": 19,
        "question": "Какой метод помогает бороться с переобучением?",
        "options": ["Dropout", "Больше эпох", "Увеличение скорости обучения", "Уменьшение данных"],
        "correct": 0
    },
    {
        "id": 20,
        "question": "Что такое компьютерное зрение?",
        "options": ["Область AI для работы с изображениями", "Программа для мониторинга", "База данных изображений",
                    "Тип нейросети"],
        "correct": 0
    }
]


# ==================== ФУНКЦИИ ДЛЯ РАБОТЫ С ПОГОДОЙ ====================

def get_weather_forecast(city):
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        'q': city,
        'appid': OPENWEATHER_API_KEY,
        'units': 'metric',
        'lang': 'ru'
    }

    try:
        resp = requests.get(url, params=params, timeout=10)

        if resp.status_code != 200:
            return None

        data = resp.json()

        if 'list' not in data:
            return None

        daily_data = {}
        for item in data['list']:
            date = item['dt_txt'].split()[0]
            temp = item['main']['temp']
            if date not in daily_data:
                daily_data[date] = {'temps': []}
            daily_data[date]['temps'].append(temp)

        forecast = []
        today = datetime.now().date()

        for i in range(3):
            date = today + timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')

            if date_str in daily_data:
                temps = daily_data[date_str]['temps']
                day_temp = round(max(temps))
                night_temp = round(min(temps))
            else:
                day_temp = '--'
                night_temp = '--'

            forecast.append({
                'weekday': get_weekday_ru(date.weekday()),
                'date': date.strftime('%d.%m'),
                'day_temp': day_temp,
                'night_temp': night_temp
            })

        return forecast

    except Exception as e:
        print(f"Ошибка получения погоды: {e}")
        return None


def get_weekday_ru(weekday):
    weekdays = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
    return weekdays[weekday]


# ==================== HTML ШАБЛОНЫ ====================

BASE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            min-height: 100vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            flex-direction: column;
        }}
        .navbar {{
            background: rgba(0,0,0,0.3);
            padding: 15px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 15px;
        }}
        .logo {{ font-size: 24px; font-weight: bold; }}
        .nav-links {{ display: flex; gap: 15px; align-items: center; flex-wrap: wrap; }}
        .nav-links a {{
            color: white;
            text-decoration: none;
            padding: 8px 16px;
            border-radius: 8px;
            transition: background 0.3s;
        }}
        .nav-links a:hover {{ background: rgba(255,255,255,0.2); }}
        .logout-btn {{
            background: rgba(255,255,255,0.2);
            border: none;
            color: white;
            padding: 8px 16px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
        }}
        .logout-btn:hover {{ background: rgba(255,255,255,0.3); }}
        .container {{ flex: 1; max-width: 1200px; margin: 30px auto; padding: 20px; width: 100%; }}
        .card {{
            background: rgba(255,255,255,0.95);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }}
        .flash-messages {{ margin-bottom: 20px; }}
        .flash {{
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 10px;
        }}
        .flash.success {{ background: #d4edda; color: #155724; }}
        .flash.error {{ background: #f8d7da; color: #721c24; }}
        .flash.warning {{ background: #fff3cd; color: #856404; }}
        .flash.info {{ background: #d1ecf1; color: #0c5460; }}
        .footer {{
            background: rgba(0,0,0,0.4);
            padding: 20px;
            text-align: center;
            margin-top: auto;
            font-size: 14px;
            color: white;
        }}
        h1, h2 {{ color: #333; margin-bottom: 20px; }}
        .btn {{
            display: inline-block;
            padding: 10px 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            text-decoration: none;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            transition: all 0.3s;
        }}
        .btn:hover {{ transform: translateY(-2px); box-shadow: 0 5px 15px rgba(102,126,234,0.4); }}
        .btn-danger {{
            background: linear-gradient(135deg, #f56565 0%, #ed64a6 100%);
        }}
        input, select {{
            width: 100%;
            padding: 12px;
            margin: 10px 0;
            border: 1px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            padding: 12px;
            text-align: center;
            border-bottom: 1px solid #eee;
        }}
        th {{
            background: #667eea;
            color: white;
        }}
        .option {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 10px;
            margin: 5px 0;
            background: #f9f9f9;
            border-radius: 8px;
            cursor: pointer;
        }}
        .option:hover {{ background: #e8f0fe; }}
        .option input {{ width: auto; margin: 0; }}
        .error {{ color: red; margin-top: 10px; }}
        .rank-1 {{ background: linear-gradient(135deg, #ffd700 0%, #ffb347 100%); font-weight: bold; }}
        .rank-2 {{ background: linear-gradient(135deg, #c0c0c0 0%, #a0a0a0 100%); font-weight: bold; }}
        .rank-3 {{ background: linear-gradient(135deg, #cd7f32 0%, #b87333 100%); color: white; font-weight: bold; }}
        @media (max-width: 768px) {{
            .navbar {{ flex-direction: column; }}
            th, td {{ font-size: 12px; padding: 8px; }}
        }}
    </style>
</head>
<body>
    <div class="navbar">
        <div class="logo">🤖 AI Quiz App</div>
        <div class="nav-links">
            <a href="/">Главная</a>
            {nav_links}
        </div>
    </div>

    <div class="container">
        {flash_messages}
        {content}
    </div>

    <footer class="footer">
        <div>© 2026 | Разработчик: <strong>Dzmitry Kapinus</strong></div>
        <div style="font-size: 12px; opacity: 0.8;">Викторина об искусственном интеллекте в Python</div>
    </footer>
</body>
</html>
"""


def render_page(content, title, nav_links, flash_messages=''):
    return BASE_HTML.format(
        title=title,
        content=content,
        nav_links=nav_links,
        flash_messages=flash_messages
    )


def get_flash_messages_html():
    messages = get_flashed_messages(with_categories=True)
    if not messages:
        return ''
    html = '<div class="flash-messages">'
    for category, message in messages:
        html += f'<div class="flash {category}">{message}</div>'
    html += '</div>'
    return html


def get_nav_links():
    if session.get('user'):
        display_name = session['user'].get('display_name', session['user'].get('username', 'Пользователь'))
        return f'''
            <a href="/quiz">🎯 Викторина</a>
            <a href="/leaderboard">🏆 Лидер-борд</a>
            <span>Привет, {display_name}!</span>
            <form method="POST" action="/logout" style="display: inline;">
                <button type="submit" class="logout-btn">Выйти</button>
            </form>
        '''
    else:
        return '''
            <a href="/register">Регистрация</a>
            <a href="/login">Вход</a>
        '''


# ==================== МАРШРУТЫ ====================

@app.route('/', methods=['GET', 'POST'])
def index():
    city = session.get('last_city', 'Minsk')
    forecast = None
    error = None

    if request.method == 'POST':
        city = request.form.get('city')
        if city:
            session['last_city'] = city
            forecast = get_weather_forecast(city)
            if not forecast:
                error = f"Не удалось получить прогноз для города '{city}'"
        else:
            error = "Введите название города"

    if not forecast and city:
        forecast = get_weather_forecast(city)

    if forecast:
        table_html = f'<h2>Прогноз для {city}</h2> <table><thead><tr><th>День недели</th><th>Дата</th><th>🌡️ Температура днём</th><th>🌙 Температура ночью</th></tr></thead><tbody>'
        for day in forecast:
            table_html += f'<tr><td>{day["weekday"]}</td><td>{day["date"]}</td><td>{day["day_temp"]}°C</td><td>{day["night_temp"]}°C</td></tr>'
        table_html += '</tbody></table>'
    else:
        table_html = f'<div class="error">{error if error else ""}</div>' if error else ''

    content = f'''
    <div class="card">
        <h1>🌤️ Прогноз погоды на 3 дня</h1>
        <form method="POST">
            <input type="text" name="city" placeholder="Введите название города" value="{city}" required>
            <button type="submit" class="btn">Узнать погоду</button>
        </form>
        {table_html}
    </div>
    '''

    return render_page(
        content=content,
        title="Погода на 3 дня",
        nav_links=get_nav_links(),
        flash_messages=get_flash_messages_html()
    )


@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None

    if request.method == 'POST':
        username = request.form.get('username')
        display_name = request.form.get('display_name')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        if not username or not display_name or not password:
            error = "Все поля обязательны!"
        elif password != confirm:
            error = "Пароли не совпадают!"
        else:
            existing_user = User.query.filter_by(username=username).first()
            if existing_user:
                error = "Логин уже существует!"
            else:
                existing_display = User.query.filter_by(display_name=display_name).first()
                if existing_display:
                    error = "Показываемое имя уже существует!"
                else:
                    new_user = User(
                        username=username,
                        display_name=display_name,
                        password_hash=User.hash_password(password)
                    )
                    db.session.add(new_user)
                    db.session.commit()
                    flash('Регистрация успешна! Теперь вы можете войти.', 'success')
                    return redirect(url_for('login'))

    content = f'''
    <div class="card" style="max-width: 400px; margin: 0 auto;">
        <h2>📝 Регистрация</h2>
        <form method="POST">
            <input type="text" name="username" placeholder="Логин" required>
            <input type="text" name="display_name" placeholder="Показываемое имя" required>
            <input type="password" name="password" placeholder="Пароль" required>
            <input type="password" name="confirm_password" placeholder="Подтвердите пароль" required>
            <button type="submit" class="btn">Зарегистрироваться</button>
        </form>
        {f'<div class="error">{error}</div>' if error else ''}
        <div style="text-align: center; margin-top: 20px;">
            <a href="/login">Уже есть аккаунт? Войти</a>
        </div>
    </div>
    '''

    return render_page(
        content=content,
        title="Регистрация",
        nav_links=get_nav_links(),
        flash_messages=get_flash_messages_html()
    )


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if not user:
            error = "Пользователь не найден!"
        elif not user.check_password(password):
            error = "Неверный пароль!"
        else:
            session['user'] = user.to_dict()
            flash('Вход выполнен успешно!', 'success')
            return redirect(url_for('index'))

    content = f'''
    <div class="card" style="max-width: 400px; margin: 0 auto;">
        <h2>🔐 Вход</h2>
        <form method="POST">
            <input type="text" name="username" placeholder="Логин" required>
            <input type="password" name="password" placeholder="Пароль" required>
            <button type="submit" class="btn">Войти</button>
        </form>
        {f'<div class="error">{error}</div>' if error else ''}
        <div style="text-align: center; margin-top: 20px;">
            <a href="/register">Нет аккаунта? Зарегистрироваться</a>
        </div>
    </div>
    '''

    return render_page(
        content=content,
        title="Вход",
        nav_links=get_nav_links(),
        flash_messages=get_flash_messages_html()
    )


@app.route('/logout', methods=['POST'])
def logout():
    save_current_session()
    session.clear()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))


def save_current_session():
    """Сохраняет текущую сессию викторины в базу данных"""
    if session.get('user') and session.get('quiz_total_score', 0) > 0:
        user = User.query.filter_by(username=session['user']['username']).first()
        if user:
            new_attempt = QuizAttempt(
                user_id=user.id,
                score=session['quiz_total_score'],
                questions_answered=session.get('questions_answered', 0)
            )
            db.session.add(new_attempt)
            db.session.commit()
            return True
    return False


@app.route('/quiz')
def quiz():
    if not session.get('user'):
        flash('Пожалуйста, войдите в систему для прохождения викторины', 'warning')
        return redirect(url_for('login'))

    user = User.query.filter_by(username=session['user']['username']).first()

    if not user:
        flash('Ошибка: пользователь не найден. Пожалуйста, войдите заново.', 'error')
        session.clear()
        return redirect(url_for('login'))

    if 'quiz_total_score' not in session:
        session['quiz_total_score'] = 0
        session['questions_answered'] = 0

    question = random.choice(QUIZ_QUESTIONS)
    session['current_question'] = question

    personal_best = db.session.query(func.max(QuizAttempt.score)).filter_by(user_id=user.id).scalar() or 0
    current_score = session.get('quiz_total_score', 0)
    questions_answered = session.get('questions_answered', 0)

    options_html = ''
    for idx, option in enumerate(question['options']):
        options_html += f'''
        <div class="option">
            <input type="radio" name="answer" value="{idx}" id="opt{idx}" required>
            <label for="opt{idx}">{option}</label>
        </div>
        '''

    progress_html = f'''
    <div style="margin-bottom: 15px; padding: 10px; background: #f0f0f0; border-radius: 10px;">
        <div style="display: flex; justify-content: space-between; flex-wrap: wrap; gap: 10px;">
            <span>📊 Отвечено вопросов: <strong>{questions_answered}</strong></span>
            <span>💯 Текущие очки: <strong>{current_score}</strong></span>
            <span>🏆 Личный рекорд: <strong>{personal_best}</strong></span>
        </div>
    </div>
    '''

    content = f'''
    <div class="card">
        <h2>🤖 Викторина об искусственном интеллекте в Python</h2>
        {progress_html}
        <div class="question">
            <h3>{question['question']}</h3>
            <form method="POST" action="/quiz/submit">
                <div class="options">
                    {options_html}
                </div>
                <input type="hidden" name="question_id" value="{question['id']}">
                <button type="submit" class="btn">Ответить</button>
            </form>
        </div>
        <div style="margin-top: 20px; display: flex; gap: 10px; justify-content: center;">
            <form method="POST" action="/quiz/save">
                <button type="submit" class="btn">💾 Сохранить результат</button>
            </form>
            <form method="POST" action="/quiz/reset">
                <button type="submit" class="btn btn-danger">🔄 Сбросить сессию</button>
            </form>
        </div>
        <div style="margin-top: 15px; text-align: center; font-size: 12px; color: #666;">
            💡 Каждый правильный ответ = +10 очков.<br>
            Нажмите "Сохранить результат", чтобы записать текущий счёт в таблицу лидеров.
        </div>
    </div>
    '''

    return render_page(
        content=content,
        title="Викторина об AI",
        nav_links=get_nav_links(),
        flash_messages=get_flash_messages_html()
    )


@app.route('/quiz/submit', methods=['POST'])
def quiz_submit():
    if not session.get('user'):
        flash('Пожалуйста, войдите в систему', 'warning')
        return redirect(url_for('login'))

    user = User.query.filter_by(username=session['user']['username']).first()
    if not user:
        flash('Ошибка: пользователь не найден.', 'error')
        session.clear()
        return redirect(url_for('login'))

    question = session.get('current_question')

    if not question:
        flash('Ошибка: вопрос не найден. Обновите страницу.', 'error')
        return redirect(url_for('quiz'))

    answer_idx = request.form.get('answer')
    correct_idx = question.get('correct')

    if correct_idx is None:
        flash('Ошибка в данных вопроса.', 'error')
        session.pop('current_question', None)
        return redirect(url_for('quiz'))

    correct_option = question['options'][correct_idx]

    if 'quiz_total_score' not in session:
        session['quiz_total_score'] = 0
    if 'questions_answered' not in session:
        session['questions_answered'] = 0

    if answer_idx is not None and int(answer_idx) == correct_idx:
        session['quiz_total_score'] += 10
        flash('✅ Правильно! +10 очков', 'success')
    else:
        flash(f'❌ Неправильно! Правильный ответ: {correct_option}', 'error')

    session['questions_answered'] += 1
    session.pop('current_question', None)

    return redirect(url_for('quiz'))


@app.route('/quiz/save', methods=['POST'])
def save_quiz_session():
    if not session.get('user'):
        flash('Пожалуйста, войдите в систему', 'warning')
        return redirect(url_for('login'))

    if session.get('quiz_total_score', 0) == 0:
        flash('Вы ещё не ответили ни на один вопрос!', 'warning')
        return redirect(url_for('quiz'))

    if save_current_session():
        flash(f'🎉 Результат {session["quiz_total_score"]} очков сохранён в таблицу лидеров!', 'success')
    else:
        flash('Ошибка при сохранении результата', 'error')

    return redirect(url_for('leaderboard'))


@app.route('/quiz/reset', methods=['POST'])
def reset_quiz_session():
    if not session.get('user'):
        flash('Пожалуйста, войдите в систему', 'warning')
        return redirect(url_for('login'))

    session.pop('quiz_total_score', None)
    session.pop('questions_answered', None)
    session.pop('current_question', None)

    flash('Сессия викторины сброшена!', 'info')
    return redirect(url_for('quiz'))


@app.route('/leaderboard')
def leaderboard():
    attempts = QuizAttempt.query.order_by(QuizAttempt.score.desc()).limit(20).all()

    if attempts:
        table_rows = ''
        for idx, attempt in enumerate(attempts):
            rank_class = ''
            if idx == 0:
                rank_class = 'rank-1'
            elif idx == 1:
                rank_class = 'rank-2'
            elif idx == 2:
                rank_class = 'rank-3'

            date_str = attempt.date.strftime('%Y-%m-%d %H:%M') if attempt.date else '—'

            table_rows += f'''
            <tr class="{rank_class}">
                <td>#{idx + 1}</td>
                <td>{attempt.user.display_name}</td>
                <td>{attempt.score}</td>
                <td>{attempt.questions_answered}</td>
                <td>{date_str}</td>
            </tr>
            '''

        table_html = f'''
        <table>
            <thead>
                <tr>
                    <th>Место</th>
                    <th>Игрок</th>
                    <th>Очки</th>
                    <th>Вопросов отвечено</th>
                    <th>Дата</th>
                </tr>
            </thead>
            <tbody>
                {table_rows}
            </tbody>
        </table>
        '''
    else:
        table_html = '<p style="text-align: center;">😢 Пока никто не сохранял результаты<br>Пройдите викторину и нажмите "Сохранить результат"!</p>'

    total_attempts = QuizAttempt.query.count()
    unique_players = db.session.query(QuizAttempt.user_id).distinct().count()

    stats_html = f'''
    <div style="margin-bottom: 20px; padding: 15px; background: #f5f5f5; border-radius: 10px;">
        <p>📊 Статистика:</p>
        <p>Всего сохранённых результатов: <strong>{total_attempts}</strong> | Участников: <strong>{unique_players}</strong></p>
    </div>
    '''

    content = f'''
    <div class="card">
        <h2>🏆 Таблица лидеров</h2>
        {stats_html}
        {table_html}
        <div style="text-align: center; margin-top: 20px;">
            <a href="/quiz" class="btn">🎯 Продолжить викторину</a>
        </div>
    </div>
    '''

    return render_page(
        content=content,
        title="Лидер-борд",
        nav_links=get_nav_links(),
        flash_messages=get_flash_messages_html()
    )


# ==================== ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ ====================

def init_db():
    """Создаёт папку instance и таблицы, если их нет"""
    # Создаём папку instance, если её нет
    if not os.path.exists('instance'):
        os.makedirs('instance')

    with app.app_context():
        db.create_all()

        # Проверяем наличие колонки questions_answered
        try:
            result = db.session.execute(text("PRAGMA table_info(quiz_attempts)")).fetchall()
            columns = [col[1] for col in result]

            if 'questions_answered' not in columns:
                db.session.execute(text("ALTER TABLE quiz_attempts ADD COLUMN questions_answered INTEGER DEFAULT 0"))
                db.session.commit()
                print("✅ Добавлена колонка questions_answered")
        except Exception as e:
            print(f"⚠️ Примечание: {e}")

        print("✅ База данных инициализирована в папке instance/")


# ==================== ЗАПУСК ====================

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=8080)
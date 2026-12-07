## Локальный запуск

1. Убедитесь, что на компьютере установлен и запущен PostgreSQL, а также подняты вспомогательные сервисы (Redis, Centrifugo, Maildev) через Docker:
   docker compose up -d redis centrifugo maildev

2. Перейдите в директорию проекта и создайте файл .env.local (скопируйте содержимое из .env.example) и укажите реальные данные для подключения:
   cd askPPL\

   SECRET_KEY=ваш_секретный_ключ  
   DEBUG=True  
   ALLOWED_HOSTS=localhost,127.0.0.1,web  

   DB_NAME=askppl_db  
   DB_USER=ваш_пользователь_pg  
   DB_PASSWORD=ваш_пароль_pg  
   DB_HOST=localhost  
   DB_PORT=5432  

   REDIS_HOST=localhost  
   REDIS_PORT=6379  
   REDIS_CACHE_DB=0  
   REDIS_BROKER_DB=1  
   REDIS_BEAT_DB=2  

   CENTRIFUGO_URL=http://localhost:8001  
   CENTRIFUGO_WS_URL=ws://localhost:8001/connection/websocket  
   CENTRIFUGO_API_KEY=askppl-super-secret-api-key  
   CENTRIFUGO_TOKEN_SECRET=askppl-super-secret-jwt-key  

   EMAIL_HOST=localhost  
   EMAIL_PORT=1025  
   EMAIL_USE_TLS=False  
   DEFAULT_FROM_EMAIL=noreply@askppl.ru  

3. Создайте и активируйте виртуальное окружение:
   python -m venv .venv
   .venv\Scripts\activate

4. Установите зависимости:
   pip install -r requirements.txt

5. Примените миграции:
   python manage.py migrate

6. (Опционально) Наполните базу тестовыми данными:
   python manage.py fill_db 10

7. Запустите веб-сервер и фоновые процессы Celery (в отдельных терминалах):
   python manage.py runserver
   celery -A askPPL worker --loglevel=info --pool=solo
   celery -A askPPL beat --loglevel=info

8. Откройте в браузере:
   - Сайт: http://127.0.0.1:8000
   - Веб-интерфейс почты (Maildev): http://127.0.0.1:1080

## Запуск через Docker Compose

1. Убедитесь, что установлен и запущен Docker Desktop.
2. Убедитесь, что в корне проекта есть файл .env.docker с настройками для Docker-сети (хосты db, redis, centrifugo, maildev).
3. Соберите и запустите все контейнеры (db, redis, web, nginx, celery_worker, celery_beat, centrifugo, maildev):
   docker compose up --build -d

4. Примените миграции внутри контейнера:
   docker compose exec web python manage.py migrate

5. (Опционально) Наполните базу тестовыми данными через Docker:
   docker compose exec web python manage.py fill_db 10

6. Откройте в браузере:
   - Сайт (через Nginx): http://localhost
   - Напрямую Gunicorn: http://localhost:8000
   - Веб-интерфейс почты (Maildev): http://localhost:1080   

7. Для остановки контейнеров (данные в БД сохранятся благодаря volume):
   docker compose down




## Отчет

### 1. Отдача статического документа напрямую через nginx

<img width="974" height="606" alt="image" src="https://github.com/user-attachments/assets/396929be-0cf4-4c26-83b2-d452f078b5a0" />

### 2. Отдача статического документа напрямую через gunicorn

<img width="974" height="490" alt="image" src="https://github.com/user-attachments/assets/7baf3fce-8d33-41d8-b0e5-aca7a1a8f055" />

### 3. Отдача динамического документа напрямую через gunicorn

<img width="974" height="558" alt="image" src="https://github.com/user-attachments/assets/620f20ed-b3d4-4aac-a657-083f5584ad5c" />

### 4. Отдача динамического документа через проксирование запроса с nginx на gunicorn

<img width="974" height="562" alt="image" src="https://github.com/user-attachments/assets/1619c058-90be-44ea-8952-b1a029adc524" />

### 5. Отдача динамического документа через проксирование запроса с nginx на gunicorn, при кэшировании ответа на nginx (proxy cache)

<img width="974" height="561" alt="image" src="https://github.com/user-attachments/assets/c5a3595f-483d-4a25-b290-7741a8cf65d2" />

### Выводы

- Через Nginx статика отдаётся в 4.7 раза быстрее, чем через Gunicorn (1982 RPS против 420 RPS), и примерно в 203 раза быстрее, чем генерация динамической страницы через Django (9.74 RPS). Nginx сам читает файл с диска и отдаёт его на уровне ОС, не запуская Python.
- proxy_cache ускоряет работу почти в 75 раз – с 10 RPS до 747 RPS (время на 1000 запросов упало со 101 сек до 1.34 сек). Начиная со второго запроса Nginx отдаёт готовую страницу сразу из своего кэша, вообще не дёргая Gunicorn и базу данных.





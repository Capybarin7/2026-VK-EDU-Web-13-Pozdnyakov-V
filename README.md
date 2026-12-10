## Локальный запуск

1. Перейдите в директорию проекта:
   cd askPPL\

3. Создайте виртуальное окружение и активируйте его:
   python -m venv .venv
   .venv\Scripts\activate

4. Установите зависимости:
   pip install -r requirements.txt

5. Запустите сервер:
   python manage.py runserver

6. Откройте в браузере: http://127.0.0.1:8000

## Запуск через Docker Compose

1. Перейдите в директорию проекта (где находится docker-compose.yml): cd askPPL\
2. Выполните команду: docker compose up --build
3. Откройте в браузере: http://127.0.0.1:8000

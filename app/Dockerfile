# Используем легкую версию образа Python
FROM python:3.12-slim

# Определяем рабочую директорию
ENV APP_DIR=/usr/src/app/
WORKDIR ${APP_DIR}

# Обновляем пакеты и ставим необходимые зависимости
RUN apt update -y && \
    apt install -y python3-dev \
    gcc \
    libpq-dev

# Устанавливаем Poetry
RUN pip install poetry

# Копируем конфигурационные файлы Poetry
COPY pyproject.toml poetry.lock ${APP_DIR}

# Устанавливаем зависимости через Poetry
RUN poetry config virtualenvs.create false && \
    poetry install --no-cache --no-interaction --no-ansi --no-root -vvv && \
    poetry show # Добавляем проверку установленных пакетов

# Копируем сам проект внутрь контейнера
COPY . ${APP_DIR}

# Экспорт порта приложения
EXPOSE 8000

# Запускаем приложение
CMD ["poetry", "run", "python", "manage.py", "runserver", "0.0.0.0:8000"]

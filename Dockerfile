FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DB_PATH=/app/data/portfolio.db

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot.py config.py database.py ./
COPY handlers ./handlers
COPY keyboards ./keyboards
COPY models ./models
COPY services ./services
COPY states ./states

RUN mkdir -p /app/data

CMD ["python", "bot.py"]

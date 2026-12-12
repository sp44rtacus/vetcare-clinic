FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    VETCARE_ENV=production \
    VETCARE_HOST=0.0.0.0 \
    VETCARE_DB_PATH=data/vetcare.db \
    VETCARE_LOG_FILE=data/application.log

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY config ./config
COPY src ./src

RUN mkdir -p /app/data

EXPOSE 8000

CMD ["python", "src/vetcare/main.py", "--web", "--host", "0.0.0.0"]

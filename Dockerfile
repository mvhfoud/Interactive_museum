FROM python:3.11-slim

ENV PIP_NO_CACHE_DIR=off \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY serveur ./serveur
COPY client ./client

EXPOSE 5000

CMD ["python", "serveur/serveur.py"]

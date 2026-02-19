FROM python:3.12.4-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copia código
COPY . .

# Usuário não-root (boa prática)
RUN useradd -m appuser
USER appuser

EXPOSE 8000

# Produção (sem reload)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

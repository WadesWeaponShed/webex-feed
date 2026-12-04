FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY update.py .
CMD ["sh", "-c", "while true; do python -u update.py; sleep 86400; done"]

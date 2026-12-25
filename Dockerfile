FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY templates templates
ENV ROOT=/data LOG_DIR=/logs
EXPOSE 8080
# 워커 1개: 로그/undo 파일 경합 방지
CMD ["gunicorn", "-b", "0.0.0.0:8080", "-w", "1", "--threads", "4", "--timeout", "300", "app:app"]

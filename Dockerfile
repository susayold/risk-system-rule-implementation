FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY lab/engine.py lab/policies.json ./
USER 10001
ENV AUDIT_DB=/tmp/events.sqlite
CMD ["uvicorn","engine:app","--host","0.0.0.0","--port","8080"]

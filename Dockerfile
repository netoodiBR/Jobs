FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home radar && mkdir -p /app/data && chown radar:radar /app/data
COPY app ./app
USER radar
ENV JOBRADAR_DB=/app/data/jobs.sqlite3
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

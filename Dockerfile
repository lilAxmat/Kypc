FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY api api
COPY services services
COPY data data
ENV DB_PATH=/data/expenses.db
CMD ["gunicorn", "-b", "0.0.0.0:5000", "--threads", "4", "api.app:create_app()"]

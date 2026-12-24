FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=10000

WORKDIR /app

COPY dashboard/requirements.txt /app/dashboard/requirements.txt
RUN pip install --no-cache-dir -r /app/dashboard/requirements.txt

COPY dashboard /app/dashboard

EXPOSE 10000

CMD ["sh", "-c", "streamlit run /app/dashboard/app.py --server.address=0.0.0.0 --server.port=${PORT:-10000} --server.headless=true"]

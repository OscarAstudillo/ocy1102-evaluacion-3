FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && groupadd -r lab && useradd -r -g lab lab \
    && install -d -o lab -g lab /logs
COPY app.py hola.py test_app.py test_hola.py ./
USER lab
EXPOSE 5000
CMD ["gunicorn", "--workers", "1", "--threads", "4", "--bind", "0.0.0.0:5000", "app:app"]

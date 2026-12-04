FROM python:3.12-alpine

WORKDIR /app

# Security gate remediation (Trivy HIGH findings): apply Alpine security fixes
RUN apk upgrade --no-cache

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip setuptools && pip install --no-cache-dir -r requirements.txt

COPY app.py .

ENV APP_PORT=8000
EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]

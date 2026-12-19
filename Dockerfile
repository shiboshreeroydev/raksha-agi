FROM python:3.12-slim
WORKDIR /srv/raksha-agi
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY cli.py .
RUN useradd -m raksha && chown -R raksha /srv/raksha-agi
USER raksha
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

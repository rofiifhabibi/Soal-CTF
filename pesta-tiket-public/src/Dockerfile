FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATABASE_PATH=/app/data/pestatiket.db
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends redis-server \
    && rm -rf /var/lib/apt/lists/*
COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/app/ /app/
COPY src/mirror_secret.sh /app/mirror_secret.sh
COPY src/entrypoint.sh /app/entrypoint.sh
COPY src/health_probe.py /app/health_probe.py
COPY src/flag /flag
RUN printf 'SIJA{p35t4_t1k37_buk4n_p35t4_fl4g}\n' > /flag.txt \
    && useradd --create-home app \
    && mkdir -p /app/data /app/public/uploads /app/backups \
    && chown -R app:app /app /flag /flag.txt \
    && chmod 755 /app/entrypoint.sh
USER app
EXPOSE 8080
ENTRYPOINT ["/app/entrypoint.sh"]

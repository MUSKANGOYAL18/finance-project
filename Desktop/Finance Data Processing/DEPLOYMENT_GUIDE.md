# Deployment Guide

## Pre-Deployment Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=False` and `ENVIRONMENT=production`
- [ ] Set `LOG_LEVEL=WARNING`
- [ ] Migrate to PostgreSQL (SQLite only for dev)
- [ ] Setup database backups
- [ ] Enable HTTPS/SSL
- [ ] Configure firewall
- [ ] Setup monitoring
- [ ] Test all endpoints in staging
- [ ] Setup CI/CD

## Local Development

```bash
git clone <repo-url> && cd Finance\ Data\ Processing
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or venv\Scripts\activate on Windows

pip install -r requirements.txt
cp .env.example .env
python -m uvicorn main:app --reload
```

### Database Setup

```bash
python db_utils.py create
python db_utils.py info
python db_utils.py backup
python db_utils.py reset
```

## Staging Deployment

```bash
ssh user@staging.yourdomain.com
cd /var/www && git clone <repo-url> finance-api && cd finance-api
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt && cp .env.example .env.staging
nano .env.staging  # edit config
```

Config:
```bash
DATABASE_URL=postgresql://staging_user:password@db.staging.internal:5432/finance_staging
SECRET_KEY=your-strong-key-here
DEBUG=False
ENVIRONMENT=staging
LOG_LEVEL=INFO
```

Start with Gunicorn:
```bash
pip install gunicorn
gunicorn main:app --workers 2 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --timeout 60
```

Nginx config at `/etc/nginx/sites-available/finance-staging`:

```nginx
upstream finance_api_staging {
    server localhost:8000;
}

server {
    listen 80;
    server_name staging-api.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name staging-api.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/staging-api.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/staging-api.yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    access_log /var/log/nginx/finance-staging-access.log;
    error_log /var/log/nginx/finance-staging-error.log;

    location / {
        proxy_pass http://finance_api_staging;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/finance-staging /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl restart nginx
```

## Production Deployment

### Setup

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3.10 python3.10-venv python3-pip \
    postgresql postgresql-client nginx certbot python3-certbot-nginx git supervisor

sudo useradd -m -s /bin/bash finance-api
sudo su - finance-api

cd ~
git clone <repo-url> app && cd app
python3.10 -m venv venv && source venv/bin/activate
pip install --upgrade pip && pip install -r requirements.txt
```

### PostgreSQL

```bash
sudo -u postgres psql

CREATE DATABASE finance_prod;
CREATE USER finance_prod_user WITH ENCRYPTED PASSWORD 'strong-password-here';
ALTER ROLE finance_prod_user SET client_encoding TO 'utf8';
ALTER ROLE finance_prod_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE finance_prod_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE finance_prod TO finance_prod_user;
\q
```

### Configuration

Create `/home/finance-api/app/.env.production`:
```bash
DATABASE_URL=postgresql://finance_prod_user:password@localhost:5432/finance_prod
SECRET_KEY=your-generated-secret-key-here
DEBUG=False
ENVIRONMENT=production
LOG_LEVEL=WARNING
```

### Supervisor Process Manager

Create `/etc/supervisor/conf.d/finance-api.conf`:

```ini
[program:finance-api]
directory=/home/finance-api/app
command=/home/finance-api/app/venv/bin/gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 127.0.0.1:8000 --timeout 60
user=finance-api
autostart=true
autorestart=true
stdout_logfile=/home/finance-api/app/logs/supervisor.log
stderr_logfile=/home/finance-api/app/logs/supervisor-error.log
environment=PATH="/home/finance-api/app/venv/bin"
```

```bash
sudo systemctl enable supervisor && sudo systemctl restart supervisor
sudo supervisorctl status
```

### Nginx

Create `/etc/nginx/sites-available/finance-api`:

```nginx
upstream finance_api {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name api.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/api.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    add_header Strict-Transport-Security "max-age=31536000" always;

    access_log /var/log/nginx/finance-api-access.log combined;
    error_log /var/log/nginx/finance-api-error.log warn;

    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=100r/m;
    limit_req zone=api_limit burst=20 nodelay;

    location / {
        proxy_pass http://finance_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/finance-api /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl restart nginx
```

SSL:
```bash
sudo certbot certonly --nginx -d api.yourdomain.com
sudo systemctl enable certbot.timer && sudo systemctl start certbot.timer
```

## Docker Deployment

```dockerfile
FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y gcc postgresql-client && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=appuser:appuser . .
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

CMD ["gunicorn", "main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    container_name: finance-db
    environment:
      POSTGRES_DB: finance_prod
      POSTGRES_USER: finance_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U finance_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  web:
    build: .
    container_name: finance-api
    environment:
      DATABASE_URL: postgresql://finance_user:${DB_PASSWORD}@db:5432/finance_prod
      SECRET_KEY: ${SECRET_KEY}
      DEBUG: "False"
      ENVIRONMENT: production
    ports:
      - "8000:8000"
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

volumes:
  postgres_data:
```

Run:
```bash
cp .env.example .env.docker && nano .env.docker
docker-compose build && docker-compose up -d
docker-compose logs -f web
```

## Cloud Deployment

### Backup

```bash
# Daily backup (crontab -e)
0 2 * * * /home/finance-api/app/backup.sh

# backup.sh
#!/bin/bash
BACKUP_DIR="/home/finance-api/backups"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump -U finance_prod_user finance_prod | gzip > "$BACKUP_DIR/finance_${DATE}.sql.gz"
find $BACKUP_DIR -name "finance_*.sql.gz" -mtime +30 -delete
```

### Restore

```bash
gunzip -c finance_20240401.sql.gz | psql -U finance_prod_user finance_prod
```

## Monitoring

Add health check endpoint:
```python
@app.get("/health")
async def health_check():
    return {"status": "healthy", "environment": os.getenv("ENVIRONMENT")}
```

Add Prometheus metrics:
```python
from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter('finance_api_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('finance_api_request_duration_seconds', 'Request duration')
```

## Performance

Database connection pooling (in database.py):
```python
engine = create_engine(DATABASE_URL, poolclass=QueuePool, pool_size=20, max_overflow=40)
```

Gunicorn workers: `(2 x CPU cores) + 1`
```bash
gunicorn main:app \
  --workers 9 \
  --worker-class uvicorn.workers.UvicornWorker \
  --worker-connections 1000
```

## Security

Rate limiting:
```python
pip install slowapi
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)

@app.get("/api/v1/records")
@limiter.limit("100/minute")
async def list_records():
    pass
```

CORS config:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
)
```

## Troubleshooting

**App won't start**
```bash
sudo tail -f /home/finance-api/app/logs/supervisor-error.log
sudo lsof -i :8000
```

**Database connection timeout**
```bash
sudo systemctl status postgresql
psql -U finance_prod_user -h localhost -d finance_prod
sudo ufw allow 5432/tcp
```

**Nginx 502 Bad Gateway**
```bash
curl http://127.0.0.1:8000
sudo tail -f /var/log/nginx/finance-api-error.log
sudo systemctl reload nginx
```

**High memory usage**
```bash
top -p $(pgrep -f gunicorn)
# Reduce workers in supervisor config, then:
sudo supervisorctl restart finance-api
```

**SSL certificate issues**
```bash
sudo certbot certificates
sudo certbot renew --force-renewal
openssl x509 -in /etc/letsencrypt/live/api.yourdomain.com/fullchain.pem -noout -dates
```

**Slow API responses**
```bash
# Enable query logging
DATABASE_ECHO=True

# Check slow queries
sudo -u postgres psql -d finance_prod -c "SELECT * FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"
```

---

**Last Updated**: 2024-04-02


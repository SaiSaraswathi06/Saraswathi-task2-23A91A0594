FROM python:3.10-slim

RUN apt-get update && apt-get install -y cron

WORKDIR /app

COPY . .

# Give python script execute permission
RUN chmod +x /app/scripts/log_2fa_cron.py
RUN chmod +x /app/entrypoint.sh

# Install python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install cron job
COPY cron/2fa-cron /etc/cron.d/2fa-cron

# Correct permissions for cron job file
RUN chmod 0644 /etc/cron.d/2fa-cron

# Register cron job
RUN crontab /etc/cron.d/2fa-cron

EXPOSE 8080

ENTRYPOINT ["./entrypoint.sh"]

FROM python:3.11-slim

WORKDIR /invoice_app

# Install libmagic dependency
RUN apt-get update && apt-get install -y libmagic1 file && rm -rf /var/lib/apt/lists/*

# Install netcat (nc)
RUN apt-get update && apt-get install -y netcat-openbsd && rm -rf /var/lib/apt/lists/*

COPY ./ /invoice_app

COPY docker/local/wait-for-host.sh /wait-for-host.sh
COPY docker/local/web-entrypoint.sh /web-entrypoint.sh

RUN chmod +x /wait-for-host.sh /web-entrypoint.sh

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt


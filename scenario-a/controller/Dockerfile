
FROM python:3.11-slim

WORKDIR /opt/osken

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir os-ken==3.1.1

EXPOSE 6633

CMD ["osken-manager", "--version"]

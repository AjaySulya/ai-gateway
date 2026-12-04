FROM python:3.12-slim

RUN apt-get update && apt-get install -y curl unzip && \
    curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && \
    apt-get install -y nodejs && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV PORT=10000 \
    NPM_CONFIG_LEGACY_PEER_DEPS=true

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Compile the SPA and its static assets into the image. Reflex production uses
# these same artifacts when the container starts, so Render doesn't need to
# install/build the frontend as part of its first live startup.
RUN reflex export --frontend-only --no-zip --env prod --ssr --loglevel debug

EXPOSE 10000

CMD ["sh", "-c", "reflex run --env prod --frontend-port ${PORT:-10000} --backend-host 0.0.0.0"]

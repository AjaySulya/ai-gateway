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

# Compile the SPA assets into the image without route prerendering. Reflex still
# compiles on startup, but production startup no longer fetches each route to
# prerender it (the step that was timing out on Render).
RUN reflex export --frontend-only --no-zip --env prod --no-ssr --loglevel debug

EXPOSE 10000

CMD ["sh", "-c", "reflex run --env prod --frontend-port ${PORT:-10000} --backend-host 0.0.0.0"]

FROM python:3.12-slim

RUN apt-get update && apt-get install -y curl unzip && \
    curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && \
    apt-get install -y nodejs && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV PORT=10000 \
    NPM_CONFIG_LEGACY_PEER_DEPS=true \
    REFLEX_SSR=false

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Set REFLEX_SSR=false for both this export and the later `reflex run` process.
# The export flag alone only affects the export process; Reflex otherwise
# defaults to prerendering in production during its startup compile.
RUN reflex export --frontend-only --no-zip --env prod --no-ssr --loglevel debug

EXPOSE 10000

CMD ["sh", "-c", "reflex run --env prod --frontend-port ${PORT:-10000} --backend-host 0.0.0.0"]

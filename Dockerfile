FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

ENV PEDAGOGIA_DB=/data/memoria.db
VOLUME ["/data"]

# MCP fala stdio: o cliente conversa com o processo, não com uma porta.
ENTRYPOINT ["pedagogia-mcp"]
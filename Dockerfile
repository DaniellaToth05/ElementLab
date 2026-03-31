FROM mcr.microsoft.com/devcontainers/typescript-node:24-trixie
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /uvx /bin/
RUN apt update && \
    apt install -y curl ca-certificates && \
    install -d /usr/share/postgresql-common/pgdg && \
    curl -o /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc --fail https://www.postgresql.org/media/keys/ACCC4CF8.asc && \
    . /etc/os-release && \
    sh -c "echo 'deb [signed-by=/usr/share/postgresql-common/pgdg/apt.postgresql.org.asc] https://apt.postgresql.org/pub/repos/apt $VERSION_CODENAME-pgdg main' > /etc/apt/sources.list.d/pgdg.list" && \
    apt update && \
    apt install -y postgresql-client-18
RUN apt install -y fastfetch
RUN apt install -y dos2unix
WORKDIR /app
COPY backend/pyproject.toml ./
COPY uv.lock* ./
RUN uv sync
COPY . .
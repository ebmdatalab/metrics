FROM postgres:17.12-bookworm@sha256:b05ed042e6779f57c6a9b67eb475035c254a7ac8b6dfb1280491aa5bd83da3b8

# Install dependencies for the TimescaleDB APT repository
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        gnupg \
    && rm -rf /var/lib/apt/lists/*

# Expected TimescaleDB repository signing key fingerprint
ARG TIMESCALEDB_GPG_FINGERPRINT=1005FB68604CE9B8F6879CF759F18EDF47F24417

# Download and verify the repository signing key
RUN set -eu; \
    curl -fsSL \
        https://packagecloud.io/timescale/timescaledb/gpgkey \
        -o /tmp/timescaledb.asc; \
    actual_fingerprint="$( \
        gpg --batch --show-keys --with-colons /tmp/timescaledb.asc \
        | awk -F: '$1 == "fpr" {print $10; exit}' \
    )"; \
    echo "Expected fingerprint: ${TIMESCALEDB_GPG_FINGERPRINT}"; \
    echo "Actual fingerprint:   ${actual_fingerprint}"; \
    test "${actual_fingerprint}" = "${TIMESCALEDB_GPG_FINGERPRINT}"; \
    gpg --batch --yes --dearmor \
        -o /usr/share/keyrings/timescaledb.gpg \
        /tmp/timescaledb.asc; \
    chmod 644 /usr/share/keyrings/timescaledb.gpg; \
    rm /tmp/timescaledb.asc

# Configure TimescaleDB APT repository
RUN echo \
    "deb [signed-by=/usr/share/keyrings/timescaledb.gpg] https://packagecloud.io/timescale/timescaledb/debian/ bookworm main" \
    > /etc/apt/sources.list.d/timescaledb.list

# Install TimescaleDB 2.30.2 for PostgreSQL 14
RUN set -eu; \
    apt-get update \
    && apt-get install -y --no-install-recommends \
        'timescaledb-2-loader-postgresql-17=2.30.2~debian12-1711' \
        'timescaledb-2-2.30.2-postgresql-17=2.30.2~debian12-1711' \
    && rm -rf /var/lib/apt/lists/*

# Run initialization SQL when creating a new database
COPY db/init.sql /docker-entrypoint-initdb.d/

USER postgres

# Preload TimescaleDB when PostgreSQL starts
CMD ["postgres", "-c", "shared_preload_libraries=timescaledb"]

# Ethos Aegis cell server / monitor bus image (stdlib only, zero deps).
# Base pinned by digest (resolved from Docker Hub 2026-12-22).
FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14
WORKDIR /app
COPY services ./services
COPY python/ethos_aegis ./python/ethos_aegis
RUN groupadd --gid 1001 aegis \
 && useradd --uid 1001 --gid aegis --shell /usr/sbin/nologin aegis \
 && chown -R aegis:aegis /app
USER 1001:1001
ENV PYTHONUNBUFFERED=1 AEGIS_HOST=0.0.0.0
# Default: monitor bus. Compose overrides per cell.
CMD ["python", "-m", "services.cells", "bus"]
LABEL org.opencontainers.image.title="Ethos Aegis cell servers" \
      org.opencontainers.image.source="https://github.com/DeontewattsV1/Ethos-Aegis-" \
      org.opencontainers.image.licenses="MIT"

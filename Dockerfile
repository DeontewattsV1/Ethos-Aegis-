# Ethos Aegis — Node SDK library image
# ghcr.io/deontewattsv1/ethos-aegis
#
# This image packages the Node SDK (sdk/node). It is a library, not a
# server: the default command loads the SDK and prints its exports as a
# smoke check, then exits. Run your own entry point with
#   docker run --rm -v "$PWD:/work" <image> node /work/your-script.js
# or use this image as a base. See docs/RELEASING.md.
#
# Base image pinned by digest (verified against Docker Hub 2026-12-19).
# Updating the base means updating this digest in the same commit.

FROM node:26-bookworm-slim@sha256:91800df00693b328158b9ed5ed77eb28d63afdba500fed37789eed57dc17e214 AS runtime

WORKDIR /app
COPY sdk/node/package.json sdk/node/package.json
COPY sdk/node/src sdk/node/src
COPY sdk/node/types sdk/node/types
COPY sdk/node/LICENSE sdk/node/LICENSE

# Remove bundled npm/corepack: runtime needs only node; bundled tar
# carries HIGH CVEs flagged by the Trivy gate (see #584).
RUN rm -rf /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/corepack \
      /usr/local/bin/npm /usr/local/bin/npx /usr/local/bin/corepack \
 && groupadd --gid 1001 aegis \
 && useradd --uid 1001 --gid aegis --shell /usr/sbin/nologin --create-home aegis \
 && chown -R aegis:aegis /app
USER aegis

ENV NODE_ENV=production \
    AEGIS_ENV=production

# Healthy means the SDK module actually loads.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD ["node", "-e", "require('./sdk/node/src/index.js'); process.exit(0)"]

CMD ["node", "-e", "const sdk = require('./sdk/node/src/index.js'); const pkg = require('./sdk/node/package.json'); console.log(pkg.name + '@' + pkg.version + ' exports: ' + Object.keys(sdk).join(', '))"]

LABEL org.opencontainers.image.title="Ethos Aegis"
LABEL org.opencontainers.image.description="Sovereign Integrity Mesh — Node SDK library image"
LABEL org.opencontainers.image.source="https://github.com/DeontewattsV1/Ethos-Aegis-"
LABEL org.opencontainers.image.url="https://github.com/DeontewattsV1/Ethos-Aegis-"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.vendor="Deonte Watts"

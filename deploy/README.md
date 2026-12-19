# Deployment (proposed)

Staged proposals only — nothing here is deployed, STIG'd, or IL-approved.
`Dockerfile.hardened` + `k8s/ethos-aegis.yaml` require: resolved base-image
digest, a real `/healthz` endpoint, signed image digest from the prepared
sbom-signing workflow, and platform-owner review (namespace, ingress, TLS,
logging, secrets management) before any environment use.
Current `/docker-compose.yml` on main is stale vs `/Dockerfile`
(`test-python` target, Node 20/Go args) and should be fixed or removed.

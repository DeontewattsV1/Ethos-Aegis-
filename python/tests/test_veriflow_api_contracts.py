"""Regression tests for API mismatches mypy surfaced in the veriflow layer.

immune_system4 called CKANClient methods with keyword arguments they did
not accept (package_id=..., fields=...) and restored a persisted
CKANCapabilityMatrix via a from_dict() that did not exist, so
refresh_resource() raised TypeError against the real client and persisted
matrices never reloaded. These tests drive the real CKANClient code paths
(only the network-facing *_show / probe methods are faked).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ethos_aegis.agents.cells import IDENTITIES, _ClaimChild, _NormalizePass, _SigilChild  # noqa: E402
from ethos_aegis.veriflow.ckan_adapter import (  # noqa: E402
    CKANCapabilityMatrix,
    CKANClient,
    CKANVersion,
    CapabilityRecord,
    ProbeEvidence,
)
from ethos_aegis.veriflow.immune_system4 import VeriflowImmuneSystem  # noqa: E402


def make_matrix() -> CKANCapabilityMatrix:
    return CKANCapabilityMatrix(
        api_base="https://example.test/api/3/action",
        version=CKANVersion.parse("2.11.4"),
        capabilities={
            "datastore": CapabilityRecord(
                name="datastore",
                state="available",
                source="test",
                detail="fixture",
                evidence=[ProbeEvidence(name="datastore", ok=True, source="test", detail="probe")],
            )
        },
        discovered_plugins=["datastore"],
        supported_actions=["status_show", "resource_show"],
        status_payload={"ckan_version": "2.11.4"},
    )


class RealPathCKANClient(CKANClient):
    """Real ingest/fingerprint logic; only network reads are faked.

    The resource payload deliberately carries no package_id, so the
    caller-supplied package_id is the only way to reach the package.
    """

    def __init__(self) -> None:
        super().__init__("https://example.test")
        self.package_show_calls: list[str] = []

    def probe_capabilities(self, *, sample_resource_id: str | None = None) -> CKANCapabilityMatrix:
        return make_matrix()

    def resource_show(self, resource_id: str) -> dict:
        return {"success": True, "result": {
            "id": resource_id,
            "name": "Quarterly Metrics",
            "format": "CSV",
            "datastore_active": False,
        }}

    def package_show(self, package_id: str) -> dict:
        self.package_show_calls.append(package_id)
        return {"success": True, "result": {"id": package_id, "title": "Growth Hub"}}


def test_capability_matrix_from_dict_round_trips_to_dict() -> None:
    matrix = make_matrix()
    restored = CKANCapabilityMatrix.from_dict(matrix.to_dict())
    assert restored.to_dict() == matrix.to_dict()
    assert restored.supports("datastore")


def test_compute_upstream_fingerprint_uses_caller_package_id() -> None:
    client = RealPathCKANClient()
    _fingerprint, _payload, _resource, package = client.compute_upstream_fingerprint(
        "res-1", package_id="pkg-9"
    )
    assert client.package_show_calls == ["pkg-9"]
    assert package is not None and package["id"] == "pkg-9"


def test_ingest_resource_uses_caller_package_id() -> None:
    client = RealPathCKANClient()
    result = client.ingest_resource("res-1", package_id="pkg-9", field_names=["name"])
    assert result.package_id == "pkg-9"
    assert result.package is not None and result.package["title"] == "Growth Hub"


def test_immune_system4_refresh_resource_against_real_client(tmp_path: Path) -> None:
    client = RealPathCKANClient()
    immune = VeriflowImmuneSystem(
        client, probe_on_startup=False, persist_host_state=True, state_dir=tmp_path
    )
    entry = immune.refresh_resource("res-1", package_id="pkg-9", field_names=["name"])
    assert entry.resource_id == "res-1"
    assert entry.package_id == "pkg-9"
    assert entry.upstream_fingerprint  # fingerprint path, not the fallback

    # A fresh instance reloads the persisted capability matrix via from_dict.
    reloaded = VeriflowImmuneSystem(
        RealPathCKANClient(), probe_on_startup=False,
        persist_host_state=True, state_dir=tmp_path,
    )
    matrix = reloaded.bootstrap(sample_resource_id="res-1")
    assert matrix.supports("datastore")
    assert matrix.version.raw == "2.11.4"


def test_cell_identity_senses_and_emits_are_tuples() -> None:
    identities = [*IDENTITIES.values(), _SigilChild.identity,
                  _NormalizePass.identity, _ClaimChild.identity]
    for identity in identities:
        assert isinstance(identity.senses, tuple), identity.name
        assert isinstance(identity.emits, tuple), identity.name

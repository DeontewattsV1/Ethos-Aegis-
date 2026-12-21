"""SecureVault AEAD tests.

Covers the v2 AES-256-GCM record format, PBKDF2 parameters, tamper
detection (HMAC tag and AEAD tag), wrong-passphrase behaviour, legacy
v1 XOR migration, and the fail-closed / explicit-obfuscation behaviour
when the optional ``cryptography`` extra is missing.
"""

import base64

import pytest
from ethos_aegis.security import vault as vault_module
from ethos_aegis.security.vault import (
    PBKDF2_ITERATIONS,
    SecureVault,
    VaultCryptoUnavailable,
    _derive_key,
    _sign,
    _xor_obfuscate,
)

pytest.importorskip("cryptography")

PASSPHRASE = "test-passphrase-aegis"
SALT = bytes(range(16))


def make_vault(passphrase=PASSPHRASE):
    return SecureVault(passphrase=passphrase, salt=SALT)


def legacy_record(key, value, passphrase=PASSPHRASE, salt=SALT):
    """Build a record exactly as the pre-AEAD (v1 XOR) vault wrote it."""
    sign_key = _derive_key(passphrase, salt, iterations=100_000)
    obfusc_key = _derive_key(passphrase + "_obfusc", salt, iterations=50_000)
    encoded = base64.b64encode(_xor_obfuscate(value.encode(), obfusc_key)).decode()
    return {
        "data": encoded,
        "tag": _sign(sign_key, f"{key}:{encoded}".encode()),
        "stored_at": "2026-12-20T00:00:00+00:00",
        "ttl": None,
    }


def test_kdf_parameters_meet_owasp_minimum():
    assert PBKDF2_ITERATIONS >= 600_000
    vault = make_vault()
    vault.store("K", "v")
    rec = vault.export_records()["K"]
    assert rec["v"] == 2
    assert rec["alg"] == "AES-256-GCM"
    assert rec["kdf"] == "PBKDF2-HMAC-SHA256"
    assert rec["iterations"] >= 600_000
    assert len(base64.b64decode(rec["salt"])) == 16
    assert len(base64.b64decode(rec["nonce"])) == 12


def test_round_trip_and_unique_salt_and_nonce():
    vault = make_vault()
    vault.store("A", "same-secret")
    first = vault.export_records()["A"]
    vault.store("A", "same-secret")
    second = vault.export_records()["A"]
    assert vault.retrieve("A") == "same-secret"
    # Same value, same passphrase: fresh salt+nonce => different ciphertext.
    assert first["salt"] != second["salt"]
    assert first["nonce"] != second["nonce"]
    assert first["data"] != second["data"]
    assert b"same-secret" not in base64.b64decode(second["data"])


def test_tampered_ciphertext_returns_none():
    vault = make_vault()
    vault.store("K", "original")
    rec = vault._store["K"]
    raw = bytearray(base64.b64decode(rec["data"]))
    raw[0] ^= 0x01
    rec["data"] = base64.b64encode(bytes(raw)).decode()
    assert vault.retrieve("K") is None


def test_tampered_aead_tag_returns_none_even_with_valid_hmac():
    """Corrupt the GCM tag, then repair the outer HMAC with the vault's
    own signing key: AEAD authentication must still reject the record."""
    vault = make_vault()
    vault.store("K", "original")
    rec = vault._store["K"]
    raw = bytearray(base64.b64decode(rec["data"]))
    raw[-1] ^= 0x01  # last 16 bytes are the GCM tag
    rec["data"] = base64.b64encode(bytes(raw)).decode()
    rec["tag"] = vault._record_tag("K", rec)
    assert vault.retrieve("K") is None


def test_tampered_hmac_tag_returns_none():
    vault = make_vault()
    vault.store("K", "original")
    vault._store["K"]["tag"] = "0" * 64
    assert vault.retrieve("K") is None


def test_record_cannot_be_moved_to_another_key():
    """Entry name is AEAD associated data (and covered by the HMAC)."""
    vault = make_vault()
    vault.store("A", "value-a")
    vault._store["B"] = dict(vault._store["A"])
    assert vault.retrieve("B") is None


def test_weakened_kdf_parameters_refused():
    vault = make_vault()
    vault.store("K", "original")
    rec = vault._store["K"]
    rec["iterations"] = 1_000
    rec["tag"] = vault._record_tag("K", rec)
    assert vault.retrieve("K") is None


def test_wrong_passphrase_cannot_read_exported_records():
    vault = make_vault()
    vault.store("API_KEY", "sk-test-value")
    records = vault.export_records()
    other = SecureVault(passphrase="wrong-passphrase", salt=SALT)
    assert other.import_records(records) == 1
    assert other.retrieve("API_KEY") is None
    # Same passphrase + salt reads them fine.
    same = make_vault()
    same.import_records(records)
    assert same.retrieve("API_KEY") == "sk-test-value"


def test_legacy_record_migrates_on_read():
    vault = make_vault()
    vault.import_records({"OLD": legacy_record("OLD", "legacy-secret")})
    assert vault.codex()["legacy_records"] == 1
    assert vault.retrieve("OLD") == "legacy-secret"
    rec = vault.export_records()["OLD"]
    assert rec["v"] == 2
    assert rec["alg"] == "AES-256-GCM"
    assert vault.codex()["legacy_records"] == 0
    assert vault.retrieve("OLD") == "legacy-secret"


def test_migrate_legacy_eagerly_upgrades_all_records():
    vault = make_vault()
    vault.import_records({
        "ONE": legacy_record("ONE", "first"),
        "TWO": legacy_record("TWO", "second"),
    })
    vault.store("NEW", "third")
    assert vault.migrate_legacy() == 2
    assert vault.codex()["legacy_records"] == 0
    assert vault.retrieve("ONE") == "first"
    assert vault.retrieve("TWO") == "second"
    assert vault.migrate_legacy() == 0


def test_tampered_legacy_record_is_not_migrated():
    vault = make_vault()
    rec = legacy_record("OLD", "legacy-secret")
    rec["tag"] = "0" * 64
    vault.import_records({"OLD": rec})
    assert vault.retrieve("OLD") is None
    assert vault.migrate_legacy() == 0
    assert vault.codex()["legacy_records"] == 1


def test_missing_cryptography_extra_fails_closed(monkeypatch):
    monkeypatch.setattr(vault_module, "_load_aesgcm", lambda: None)
    with pytest.raises(VaultCryptoUnavailable, match=r"python\[crypto\]"):
        SecureVault(passphrase=PASSPHRASE)


def test_obfuscation_mode_requires_explicit_opt_in(monkeypatch):
    monkeypatch.setattr(vault_module, "_load_aesgcm", lambda: None)
    vault = SecureVault(passphrase=PASSPHRASE, salt=SALT,
                        allow_obfuscation=True)
    vault.store("K", "value")
    assert vault.retrieve("K") == "value"
    assert vault.codex()["mode"] == "obfuscation-only (NOT encryption)"
    # Obfuscation mode writes legacy-format records, never v2 claims.
    assert "v" not in vault.export_records()["K"]


def test_codex_reports_aead_mode():
    vault = make_vault()
    assert vault.codex()["mode"] == "AES-256-GCM"
    assert vault.codex()["format_version"] == 2


def test_export_state_round_trip_default_constructed_vaults():
    """A default-constructed (random-salt) vault's export must be
    readable by an independently constructed vault with the same
    passphrase — the salt travels with the state export."""
    vault = SecureVault(passphrase=PASSPHRASE)
    vault.store("API_KEY", "sk-test-value")
    state = vault.export_state()
    restored = SecureVault.from_state(state, passphrase=PASSPHRASE)
    assert restored.retrieve("API_KEY") == "sk-test-value"
    wrong = SecureVault.from_state(state, passphrase="wrong-passphrase")
    assert wrong.retrieve("API_KEY") is None

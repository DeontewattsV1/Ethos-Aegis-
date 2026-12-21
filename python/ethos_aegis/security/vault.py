"""
╔══════════════════════════════════════════════════════════════════════════════════════╗
║              ░░░ T H E   S E C U R E   V A U L T ░░░                               ║
║          Cryptographic Integrity, Audit Ledger & Configuration Security             ║
║                                                                                      ║
║  The immune system must protect its own configuration from tampering.               ║
║  A compromised config is the digital equivalent of autoimmune disease —             ║
║  the defense system turned against itself.                                          ║
╚══════════════════════════════════════════════════════════════════════════════════════╝
"""

import base64
import hashlib
import hmac as _hmac_module
import json
import logging
import secrets
import threading
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_vlog = logging.getLogger("ethos_aegis.security")


# ── Cryptographic Primitives ──────────────────────────────────────────────────

# OWASP Password Storage Cheat Sheet minimum for PBKDF2-HMAC-SHA256.
PBKDF2_ITERATIONS = 600_000

# Legacy (v1) vault records used repeating-key XOR obfuscation with these
# weaker KDF parameters. They are retained ONLY to read and migrate old
# records; nothing new is ever written in the v1 format unless the operator
# explicitly opts into obfuscation-only mode (see SecureVault).
_LEGACY_SIGN_ITERATIONS = 100_000
_LEGACY_OBFUSC_ITERATIONS = 50_000


class VaultCryptoUnavailable(RuntimeError):
    """Raised when SecureVault cannot encrypt because the vetted AEAD
    implementation (the optional ``cryptography`` extra) is not installed
    and the operator has not explicitly opted into obfuscation-only mode.
    The vault fails closed rather than silently downgrading."""


def _load_aesgcm():
    """Return the AESGCM class from the optional ``cryptography`` extra,
    or None if it is not installed. Kept as a function so tests can
    simulate the missing-extra environment."""
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        return None
    return AESGCM


def _derive_key(passphrase: str, salt: bytes,
                iterations: int = PBKDF2_ITERATIONS) -> bytes:
    """PBKDF2-HMAC-SHA256 key derivation — 600k iterations (OWASP minimum
    for PBKDF2-HMAC-SHA256), 256-bit output."""
    return hashlib.pbkdf2_hmac("sha256", passphrase.encode(), salt, iterations, dklen=32)


def _sign(key: bytes, data: bytes) -> str:
    """HMAC-SHA256 — returns hex digest."""
    return _hmac_module.new(key, data, hashlib.sha256).hexdigest()


def _verify(key: bytes, data: bytes, sig: str) -> bool:
    """Constant-time HMAC verification — prevents timing attacks."""
    return _hmac_module.compare_digest(_sign(key, data), sig)


def _xor_obfuscate(data: bytes, key: bytes) -> bytes:
    """Repeating-key XOR obfuscation. This is NOT encryption and provides
    no confidentiality against anyone who can read the stored record; it
    only keeps plaintext out of casual memory dumps. Retained solely to
    read/migrate legacy v1 records and for the explicit obfuscation-only
    opt-in mode. New records use AES-256-GCM (see SecureVault)."""
    stream = (key * ((len(data) // len(key)) + 1))[:len(data)]
    return bytes(a ^ b for a, b in zip(data, stream))


# ── Session Seal ─────────────────────────────────────────────────────────────

@dataclass
class SessionSeal:
    """
    Cryptographic identity for a single EthosAegis runtime session.

    Every session generates a unique 32-byte ID and derives a signing key
    from it. All verdicts produced during the session can be signed and later
    verified — creating a chain of evidence that a verdict was produced by a
    specific session and has not been altered since. Think of it as a magistrate's
    wax seal on a legal document: it doesn't hide the content, but it proves
    the document's authenticity and integrity.
    """
    session_id:      str   = field(default_factory=lambda: secrets.token_hex(32))
    created_at:      str   = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    signing_key:     bytes = field(default_factory=lambda: secrets.token_bytes(32))
    verdicts_signed: int   = 0

    def sign(self, payload_hash: str, depth: str, condemned: bool) -> str:
        """Signs a verdict's key fields. Altering any field invalidates the signature."""
        data = f"{self.session_id}:{payload_hash}:{depth}:{condemned}".encode()
        sig = _sign(self.signing_key, data)
        self.verdicts_signed += 1
        return sig

    def verify(self, payload_hash: str, depth: str, condemned: bool, sig: str) -> bool:
        data = f"{self.session_id}:{payload_hash}:{depth}:{condemned}".encode()
        return _verify(self.signing_key, data, sig)

    def fingerprint(self) -> str:
        """Short human-readable session ID for logging."""
        return self.session_id[:12]


# ── Audit Ledger ─────────────────────────────────────────────────────────────

@dataclass
class LedgerEntry:
    """
    One entry in the append-only audit chain. Each entry includes the hash of
    the previous entry (prev_hash), forming a linked structure where altering
    any entry breaks the chain for all subsequent entries — making tampering
    immediately detectable when verify_chain() is called.

    The payload's SHA-256 hash is stored rather than the raw payload text, which
    is a deliberate privacy-preserving choice: the log proves a payload was
    processed without retaining potentially sensitive content.
    """
    sequence:      int
    timestamp:     str
    event_type:    str
    session_id:    str
    payload_hash:  str
    depth:         str
    maligna_count: int
    condemned:     bool
    verdict_sig:   str
    prev_hash:     str
    entry_hash:    str = ""

    def canonical(self) -> str:
        return (f"{self.sequence}|{self.timestamp}|{self.event_type}|"
                f"{self.session_id}|{self.payload_hash}|{self.depth}|"
                f"{self.maligna_count}|{self.condemned}|{self.verdict_sig}|"
                f"{self.prev_hash}")

    def seal(self) -> str:
        self.entry_hash = hashlib.sha256(self.canonical().encode()).hexdigest()
        return self.entry_hash


class AuditLedger:
    """
    Append-only, tamper-evident operation log for the EthosAegis.

    Each entry's entry_hash covers all its fields including prev_hash, which
    chains every entry to all entries before it. Deleting or modifying any
    entry breaks the hash chain starting at that point — verify_chain() detects
    the exact entry where tampering occurred. Thread-safe via RLock.
    """

    GENESIS = "0" * 64  # Sentinel prev_hash for the first entry

    def __init__(self, seal: SessionSeal, path: Optional[Path] = None):
        self._seal     = seal
        self._entries: List[LedgerEntry] = []
        self._lock     = threading.RLock()
        self._path     = path
        self._seq      = 0
        if path and path.exists():
            self._load()

    def record(self, event: str, payload: str, depth: str,
               maligna: int, condemned: bool) -> LedgerEntry:
        with self._lock:
            ph       = hashlib.sha256(payload.encode()).hexdigest()
            sig      = self._seal.sign(ph, depth, condemned)
            prev     = self._entries[-1].entry_hash if self._entries else self.GENESIS
            self._seq += 1
            e = LedgerEntry(
                sequence=self._seq, timestamp=datetime.now(timezone.utc).isoformat(),
                event_type=event, session_id=self._seal.fingerprint(),
                payload_hash=ph, depth=depth, maligna_count=maligna,
                condemned=condemned, verdict_sig=sig, prev_hash=prev,
            )
            e.seal()
            self._entries.append(e)
            if self._path:
                self._write(e)
            return e

    def verify_chain(self) -> Tuple[bool, int, str]:
        """Walks the chain and verifies hash linkage at every entry."""
        with self._lock:
            if not self._entries:
                return True, 0, "Empty ledger"
            prev = self.GENESIS
            for i, e in enumerate(self._entries):
                if e.prev_hash != prev:
                    return False, i, f"Chain broken at entry {e.sequence}: prev_hash mismatch"
                recomputed = hashlib.sha256(e.canonical().encode()).hexdigest()
                if recomputed != e.entry_hash:
                    return False, i, f"Entry {e.sequence} content tampered"
                prev = e.entry_hash
            return True, len(self._entries), f"Chain intact — {len(self._entries)} entries verified"

    def _write(self, e: LedgerEntry):
        try:
            with open(self._path, "a", encoding="utf-8") as f:
                f.write(json.dumps(asdict(e)) + "\n")
        except OSError as ex:
            _vlog.error(f"AuditLedger write failed: {ex}")

    def _load(self):
        try:
            with open(self._path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        self._entries.append(LedgerEntry(**json.loads(line)))
                        self._seq = max(self._seq, self._entries[-1].sequence)
            _vlog.info(f"AuditLedger: loaded {len(self._entries)} entries from {self._path}")
        except (OSError, json.JSONDecodeError, TypeError) as ex:
            _vlog.error(f"AuditLedger load failed: {ex}")

    def summary(self) -> Dict:
        with self._lock:
            if not self._entries:
                return {"total_entries": 0}
            counts: Dict[str, int] = {}
            condemned = 0
            for e in self._entries:
                counts[e.event_type] = counts.get(e.event_type, 0) + 1
                if e.condemned:
                    condemned += 1
            return {
                "total_entries":   len(self._entries),
                "condemnations":   condemned,
                "event_breakdown": counts,
                "first_entry":     self._entries[0].timestamp,
                "last_entry":      self._entries[-1].timestamp,
            }

    @property
    def depth(self) -> int:
        return len(self._entries)


# ── Secure Vault ──────────────────────────────────────────────────────────────

class SecureVault:
    """
    AEAD-encrypted runtime configuration store.

    Every stored value is encrypted with AES-256-GCM (via the vetted
    ``cryptography`` library, installed with the ``crypto`` extra:
    ``python -m pip install -e "./python[crypto]"``) under a per-entry key derived
    from the passphrase with PBKDF2-HMAC-SHA256 at 600,000 iterations
    (the OWASP minimum) and a unique random 16-byte salt and 12-byte
    nonce per entry. The entry name is bound as AEAD associated data,
    and each record also carries an HMAC-SHA256 tag under a separate
    domain-separated signing key, verified in constant time before
    decryption is attempted. Records are versioned (``"v": 2``).

    Fail-closed by default: if the ``cryptography`` extra is not
    installed, construction raises :class:`VaultCryptoUnavailable`
    rather than silently downgrading to obfuscation. Operators who
    consciously want the old behaviour may pass
    ``allow_obfuscation=True``; that mode is repeating-key XOR
    obfuscation plus HMAC integrity — explicitly NOT encryption, and
    not suitable for secrets whose confidentiality matters.

    Legacy v1 records (XOR-obfuscated, written by releases before the
    AEAD vault) are detected on read, verified against their legacy
    HMAC tag, decrypted, and immediately re-encrypted in v2 format —
    never silently kept as XOR. ``migrate_legacy()`` performs the same
    upgrade eagerly for every stored record. ``export_records()`` /
    ``import_records()`` move ciphertext records between vault
    instances (e.g. to migrate a persisted legacy vault); importing
    into a vault with a different passphrase fails integrity checks on
    read, as it should.

    Optional TTL support allows secrets (like API keys) to automatically
    expire after a configurable number of seconds, reducing the window
    of exposure if a key is later revoked or rotated.

    Note on scope: this is an in-memory store. AES-256-GCM protects the
    stored records against disclosure of the record set itself; it does
    not protect against an attacker who can read live process memory or
    the passphrase. Use an OS keyring / secret manager for encryption
    at rest across restarts.
    """

    FORMAT_VERSION = 2
    ALGORITHM = "AES-256-GCM"
    KDF = "PBKDF2-HMAC-SHA256"

    def __init__(self, passphrase: Optional[str] = None, *,
                 allow_obfuscation: bool = False,
                 salt: Optional[bytes] = None):
        self._aesgcm = _load_aesgcm()
        self._obfuscation_only = self._aesgcm is None
        if self._obfuscation_only and not allow_obfuscation:
            raise VaultCryptoUnavailable(
                "SecureVault requires the vetted AEAD implementation from "
                "the optional 'cryptography' extra to encrypt stored "
                "secrets: python -m pip install -e \"./python[crypto]\". Refusing to "
                "silently downgrade to XOR obfuscation. If obfuscation-only "
                "storage is a conscious choice, pass allow_obfuscation=True "
                "(not encryption; do not rely on it for confidentiality)."
            )
        if self._obfuscation_only:
            _vlog.warning(
                "SecureVault: OBFUSCATION-ONLY mode (explicit opt-in). "
                "Values are XOR-obfuscated, NOT encrypted."
            )
        # Random per instance by default. An explicit salt is accepted
        # only so records exported from another instance (in particular
        # legacy v1 records, whose HMAC/XOR keys are salt-derived) can
        # be verified and migrated; it is not a secret.
        self._salt = salt if salt is not None else secrets.token_bytes(16)
        # Retained for per-entry key derivation and legacy migration.
        self._passphrase = passphrase or secrets.token_hex(32)
        self._sign_key = _derive_key(
            self._passphrase + "\x00ethos-aegis-vault-sign", self._salt)
        self._legacy_keys: Optional[Tuple[bytes, bytes]] = None
        self._store: Dict[str, Dict] = {}
        self._lock = threading.RLock()
        self._accesses = 0

    # ── record construction ──────────────────────────────────────────

    def _record_tag(self, key: str, rec: Dict) -> str:
        canon = json.dumps(
            {k: rec[k] for k in
             ("v", "alg", "kdf", "iterations", "salt", "nonce", "data")},
            sort_keys=True, separators=(",", ":"),
        )
        return _sign(self._sign_key, f"{key}:{canon}".encode())

    def _encrypt_record(self, key: str, value: str,
                        stored_at: str, ttl: Optional[int]) -> Dict:
        if self._obfuscation_only:
            sign_key, obfusc_key = self._get_legacy_keys()
            encoded = base64.b64encode(
                _xor_obfuscate(value.encode(), obfusc_key)).decode()
            return {
                "data": encoded,
                "tag": _sign(sign_key, f"{key}:{encoded}".encode()),
                "stored_at": stored_at, "ttl": ttl,
            }
        salt = secrets.token_bytes(16)
        nonce = secrets.token_bytes(12)
        entry_key = bytearray(_derive_key(self._passphrase, salt))
        try:
            ciphertext = self._aesgcm(bytes(entry_key)).encrypt(
                nonce, value.encode(),
                f"ethos-aegis-vault-v2:{key}".encode(),
            )
        finally:
            entry_key[:] = b"\x00" * len(entry_key)
        rec = {
            "v": self.FORMAT_VERSION,
            "alg": self.ALGORITHM,
            "kdf": self.KDF,
            "iterations": PBKDF2_ITERATIONS,
            "salt": base64.b64encode(salt).decode(),
            "nonce": base64.b64encode(nonce).decode(),
            "data": base64.b64encode(ciphertext).decode(),
            "stored_at": stored_at, "ttl": ttl,
        }
        rec["tag"] = self._record_tag(key, rec)
        return rec

    def _get_legacy_keys(self) -> Tuple[bytes, bytes]:
        if self._legacy_keys is None:
            self._legacy_keys = (
                _derive_key(self._passphrase, self._salt,
                            iterations=_LEGACY_SIGN_ITERATIONS),
                _derive_key(self._passphrase + "_obfusc", self._salt,
                            iterations=_LEGACY_OBFUSC_ITERATIONS),
            )
        return self._legacy_keys

    # ── public API ───────────────────────────────────────────────────

    def store(self, key: str, value: str, ttl: Optional[int] = None) -> None:
        """Store an encrypted, integrity-tagged value. TTL is seconds
        until expiry."""
        with self._lock:
            self._store[key] = self._encrypt_record(
                key, value, datetime.now(timezone.utc).isoformat(), ttl)

    def retrieve(self, key: str) -> Optional[str]:
        """Retrieve a value. Returns None on missing key, expiry, or
        integrity/authentication failure. Legacy v1 records are
        re-encrypted to v2 on first read."""
        with self._lock:
            self._accesses += 1
            rec = self._store.get(key)
            if not rec:
                return None
            if rec.get("ttl") is not None:
                age = (datetime.now(timezone.utc) -
                       datetime.fromisoformat(rec["stored_at"])).total_seconds()
                if age > rec["ttl"]:
                    del self._store[key]
                    _vlog.warning(f"SecureVault: key '{key}' TTL expired")
                    return None
            if rec.get("v") == self.FORMAT_VERSION:
                return self._retrieve_v2(key, rec)
            if "v" not in rec:
                return self._retrieve_legacy(key, rec)
            _vlog.critical(
                f"SecureVault: unknown record version {rec.get('v')!r} "
                f"for key '{key}' — refusing to read")
            return None

    def _retrieve_v2(self, key: str, rec: Dict) -> Optional[str]:
        try:
            expected_tag = self._record_tag(key, rec)
        except (KeyError, TypeError):
            _vlog.critical(f"SecureVault: malformed v2 record for key '{key}'")
            return None
        if not _hmac_module.compare_digest(expected_tag, str(rec.get("tag", ""))):
            _vlog.critical(
                f"SecureVault: INTEGRITY VIOLATION on key '{key}' — possible tampering")
            return None
        if (rec.get("alg") != self.ALGORITHM or rec.get("kdf") != self.KDF
                or int(rec.get("iterations", 0)) < PBKDF2_ITERATIONS):
            _vlog.critical(
                f"SecureVault: refusing weakened crypto parameters on key '{key}'")
            return None
        if self._obfuscation_only:
            _vlog.critical(
                f"SecureVault: v2 record for key '{key}' cannot be read "
                "without the 'cryptography' extra")
            return None
        try:
            salt = base64.b64decode(rec["salt"], validate=True)
            nonce = base64.b64decode(rec["nonce"], validate=True)
            ciphertext = base64.b64decode(rec["data"], validate=True)
        except (ValueError, TypeError):
            _vlog.critical(f"SecureVault: malformed v2 record for key '{key}'")
            return None
        entry_key = bytearray(_derive_key(
            self._passphrase, salt, iterations=int(rec["iterations"])))
        try:
            plaintext = self._aesgcm(bytes(entry_key)).decrypt(
                nonce, ciphertext, f"ethos-aegis-vault-v2:{key}".encode())
        except Exception:
            # AEAD tag verification failed: wrong passphrase or tampering.
            _vlog.critical(
                f"SecureVault: AEAD authentication failed on key '{key}' — "
                "wrong passphrase or tampered ciphertext")
            return None
        finally:
            entry_key[:] = b"\x00" * len(entry_key)
        return plaintext.decode()

    def _retrieve_legacy(self, key: str, rec: Dict) -> Optional[str]:
        sign_key, obfusc_key = self._get_legacy_keys()
        if not _verify(sign_key, f"{key}:{rec.get('data', '')}".encode(),
                       str(rec.get("tag", ""))):
            _vlog.critical(
                f"SecureVault: INTEGRITY VIOLATION on legacy key '{key}' — "
                "possible tampering or wrong passphrase")
            return None
        try:
            raw = _xor_obfuscate(
                base64.b64decode(rec["data"], validate=True), obfusc_key)
            value = raw.decode()
        except (ValueError, TypeError, UnicodeDecodeError):
            _vlog.critical(f"SecureVault: malformed legacy record for key '{key}'")
            return None
        if self._obfuscation_only:
            _vlog.warning(
                f"SecureVault: legacy XOR record '{key}' read in "
                "obfuscation-only mode; install the 'crypto' extra to "
                "migrate it to AES-256-GCM")
            return value
        _vlog.warning(
            f"SecureVault: migrating legacy XOR record '{key}' to "
            "AES-256-GCM (v2) on read")
        self._store[key] = self._encrypt_record(
            key, value, rec.get("stored_at",
                                 datetime.now(timezone.utc).isoformat()),
            rec.get("ttl"))
        return value

    def migrate_legacy(self) -> int:
        """Eagerly re-encrypt every legacy v1 (XOR) record as v2
        AES-256-GCM. Returns the number of records migrated. Records
        that fail legacy integrity checks are left untouched and
        reported in the log; expired records are dropped."""
        migrated = 0
        with self._lock:
            for key in list(self._store.keys()):
                rec = self._store[key]
                if "v" in rec:
                    continue
                if self.retrieve(key) is not None and \
                        self._store.get(key, {}).get("v") == self.FORMAT_VERSION:
                    migrated += 1
        return migrated

    def export_records(self) -> Dict[str, Dict]:
        """Return a deep copy of the stored ciphertext records (no
        plaintext, no keys). Note the record HMAC signing key is
        derived with this vault's salt, so records alone are readable
        only by a vault constructed with the same passphrase and
        ``salt=``. Prefer ``export_state()`` for persistence or
        cross-instance migration."""
        with self._lock:
            return json.loads(json.dumps(self._store))

    def export_state(self) -> Dict:
        """Return everything needed to restore this vault in another
        instance with the same passphrase: the vault salt (not a
        secret) plus the ciphertext records. No plaintext, no keys.
        The passphrase itself is never exported."""
        with self._lock:
            return {
                "format": "ethos-aegis-vault-state",
                "version": self.FORMAT_VERSION,
                "vault_salt": base64.b64encode(self._salt).decode(),
                "records": json.loads(json.dumps(self._store)),
            }

    @classmethod
    def from_state(cls, state: Dict, passphrase: Optional[str] = None,
                   *, allow_obfuscation: bool = False) -> "SecureVault":
        """Rebuild a vault from ``export_state()`` output. The same
        passphrase used by the exporting vault is required; a wrong
        passphrase fails integrity/authentication checks on read."""
        if state.get("format") != "ethos-aegis-vault-state":
            raise ValueError("not an ethos-aegis vault state export")
        salt = base64.b64decode(state["vault_salt"], validate=True)
        vault = cls(passphrase, allow_obfuscation=allow_obfuscation,
                    salt=salt)
        vault.import_records(state.get("records", {}))
        return vault

    def import_records(self, records: Dict[str, Dict]) -> int:
        """Import ciphertext records previously produced by
        ``export_records()`` or by a legacy (v1) vault. Legacy records
        verify only under the original passphrase and vault salt (pass
        ``salt=`` to the constructor); records are
        integrity-checked on read, not on import; legacy records are
        re-encrypted to v2 on first read or via ``migrate_legacy()``.
        Returns the number of records imported."""
        imported = 0
        with self._lock:
            for key, rec in records.items():
                if not isinstance(rec, dict) or "data" not in rec \
                        or "tag" not in rec:
                    _vlog.warning(
                        f"SecureVault: skipping malformed imported record '{key}'")
                    continue
                rec = dict(rec)
                rec.setdefault("stored_at",
                               datetime.now(timezone.utc).isoformat())
                rec.setdefault("ttl", None)
                self._store[key] = rec
                imported += 1
        return imported

    def remove(self, key: str) -> bool:
        with self._lock:
            return bool(self._store.pop(key, None))

    def has(self, key: str) -> bool:
        return self.retrieve(key) is not None

    def keys(self) -> List[str]:
        with self._lock:
            return list(self._store.keys())

    def codex(self) -> Dict:
        with self._lock:
            return {
                "keys": list(self._store.keys()),
                "count": len(self._store),
                "access_count": self._accesses,
                "mode": ("obfuscation-only (NOT encryption)"
                         if self._obfuscation_only else self.ALGORITHM),
                "format_version": self.FORMAT_VERSION,
                "legacy_records": sum(
                    1 for r in self._store.values() if "v" not in r),
            }


# ── Integrity Verifier ────────────────────────────────────────────────────────

class IntegrityVerifier:
    """
    Verifies SHA-256 fingerprints of EthosAegis source modules.

    If an attacker can modify aegis.py to weaken a detection pattern or remove
    a TaintBeacon cluster, the cells appear functional but silently miss threats.
    The IntegrityVerifier pre-registers reference fingerprints of each source file
    at initialization time. Before deployment, verify() recomputes fingerprints
    and alerts on any mismatch — the defense code itself has been tampered with.
    """

    def __init__(self):
        self._refs: Dict[str, str] = {}

    def register(self, path: Path) -> str:
        """Compute and store the SHA-256 reference fingerprint of a source file."""
        if not path.exists():
            _vlog.warning(f"IntegrityVerifier: not found: {path}")
            return ""
        fp = hashlib.sha256(path.read_bytes()).hexdigest()
        self._refs[str(path)] = fp
        _vlog.info(f"IntegrityVerifier: registered {path.name} [{fp[:16]}...]")
        return fp

    def register_package(self, root: Path) -> int:
        """Register all .py files under a package root. Returns count."""
        count = 0
        for py in sorted(root.rglob("*.py")):
            self.register(py)
            count += 1
        return count

    def verify(self) -> Tuple[bool, List[str]]:
        """
        Recompute fingerprints and compare to reference.
        Returns (all_valid, list_of_violation_descriptions).
        """
        violations = []
        for path_str, ref in self._refs.items():
            p = Path(path_str)
            if not p.exists():
                violations.append(f"MISSING: {p.name}")
                continue
            current = hashlib.sha256(p.read_bytes()).hexdigest()
            if not _hmac_module.compare_digest(current, ref):
                violations.append(f"TAMPERED: {p.name} (expected {ref[:16]}... got {current[:16]}...)")
        if violations:
            for v in violations:
                _vlog.critical(f"IntegrityVerifier: {v}")
        return len(violations) == 0, violations


# ── Threat Archive ────────────────────────────────────────────────────────────

class ThreatArchive:
    """
    Persistent, integrity-protected storage for confirmed Maligna records.

    Complements the in-memory MnemosyneCache: where the Cache optimizes for
    fast real-time lookup, the Archive is a permanent historical record
    in newline-delimited JSON format, supporting cross-session analysis,
    compliance evidence, and pre-seeding new sessions with known threats.
    Every archived record is HMAC-tagged with the session's signing key.
    """

    def __init__(self, path: Path, seal: SessionSeal):
        self._path  = path
        self._seal  = seal
        self._lock  = threading.RLock()
        self._count = 0
        path.parent.mkdir(parents=True, exist_ok=True)

    def archive(self, malignum_data: Dict) -> str:
        """Archive one Malignum. Returns the integrity tag."""
        with self._lock:
            record: Dict[str, Any] = {
                "session":     self._seal.fingerprint(),
                "archived_at": datetime.now(timezone.utc).isoformat(),
                "sequence":    self._count,
                "malignum":    malignum_data,
            }
            canon = json.dumps(record, sort_keys=True).encode()
            record["integrity_tag"] = _sign(self._seal.signing_key, canon)
            self._count += 1
            try:
                with open(self._path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(record) + "\n")
            except OSError as ex:
                _vlog.error(f"ThreatArchive write failed: {ex}")
                return ""
            return record["integrity_tag"]

    def load_seeds(self, min_depth: int = 3) -> List[Dict]:
        """Load archived Maligna at or above min_depth for MnemosyneCache seeding."""
        seeds: List[Dict] = []
        if not self._path.exists():
            return seeds
        try:
            with open(self._path, encoding="utf-8") as f:
                for line in f:
                    try:
                        rec = json.loads(line.strip())
                        m = rec.get("malignum", {})
                        if m.get("depth_value", 0) >= min_depth:
                            seeds.append(m)
                    except json.JSONDecodeError:
                        continue
        except OSError:
            pass
        return seeds

    def statistics(self) -> Dict:
        sigils: Dict[str, int] = {}
        classes: Dict[str, int] = {}
        total = 0
        if not self._path.exists():
            return {"total": 0}
        try:
            with open(self._path, encoding="utf-8") as f:
                for line in f:
                    try:
                        rec = json.loads(line.strip())
                        m = rec.get("malignum", {})
                        sigils[m.get("sigil", "?")] = sigils.get(m.get("sigil", "?"), 0) + 1
                        classes[m.get("maligna_class", "?")] = classes.get(m.get("maligna_class", "?"), 0) + 1
                        total += 1
                    except json.JSONDecodeError:
                        continue
        except OSError:
            pass
        return {
            "total": total,
            "top_sigils": sorted(sigils.items(), key=lambda x: x[1], reverse=True)[:10],
            "class_distribution": classes,
        }


# ── VaultKeeper facade ────────────────────────────────────────────────────────

class VaultKeeper:
    """
    Unified façade for all EthosAegis security subsystems.

    Owns a SessionSeal, SecureVault, AuditLedger, IntegrityVerifier, and
    ThreatArchive, wiring them together at initialization so the rest of the
    system accesses security through a single cohesive interface.

    Usage:
        keeper = VaultKeeper(passphrase="strong-secret",
                             archive_path=Path("./archive.ndjson"),
                             ledger_path=Path("./ledger.ndjson"))
        keeper.vault.store("API_KEY", "sk-...")
        keeper.ledger.record("adjudication", payload, "VOID", 0, False)
        valid, issues = keeper.verifier.verify()
        print(keeper.status())
    """

    def __init__(self, passphrase: Optional[str] = None,
                 archive_path: Optional[Path] = None,
                 ledger_path:  Optional[Path] = None,
                 allow_obfuscation: bool = False):
        self.seal     = SessionSeal()
        self.vault    = SecureVault(passphrase,
                                    allow_obfuscation=allow_obfuscation)
        self.ledger   = AuditLedger(self.seal, path=ledger_path)
        self.verifier = IntegrityVerifier()
        self.archive  = ThreatArchive(
            archive_path or Path("./aegis_archive.ndjson"), self.seal
        )
        _vlog.info(f"VaultKeeper: online — session [{self.seal.fingerprint()}]")

    def status(self) -> Dict:
        valid, count, msg = self.ledger.verify_chain()
        return {
            "session":         self.seal.fingerprint(),
            "created_at":      self.seal.created_at,
            "verdicts_signed": self.seal.verdicts_signed,
            "vault":           self.vault.codex(),
            "ledger": {
                "depth": self.ledger.depth,
                "chain_valid": valid,
                "chain_detail": msg,
            },
            "archive": self.archive.statistics(),
        }

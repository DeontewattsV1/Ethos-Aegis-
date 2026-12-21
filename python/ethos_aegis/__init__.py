"""
ethos_aegis — The Sovereign Integrity Mesh for AI

A living, adaptive digital immune architecture that maps every biological
defense mechanism into rigorous computational infrastructure for the
purification of AI systems.

Quick start:
    from ethos_aegis import EthosAegis, AegisVitality

    aegis    = EthosAegis()
    vitality = AegisVitality(aegis)
    vitality.nourish()
    vitality.exercise()

    verdict, notes = vitality.adjudicate_with_vitality("user input")
    print(verdict.axiological_report)
"""

import logging as _logging

# Library logging is quiet by default: a NullHandler on the package logger
# (and on the per-cell "EthosAegis.*" loggers) keeps the chronicle off
# stderr until the host application configures logging, e.g.
# logging.basicConfig(level=logging.INFO).
for _logger_name in ("ethos_aegis", "EthosAegis"):
    _package_logger = _logging.getLogger(_logger_name)
    if not any(isinstance(h, _logging.NullHandler) for h in _package_logger.handlers):
        _package_logger.addHandler(_logging.NullHandler())
del _logging, _logger_name, _package_logger

from ethos_aegis.core.aegis import (
    EthosAegis,
    AegisVerdict,
    Malignum,
    MalignaClass,
    CorruptionDepth,
    SentinelCell,
    VanguardProbe,
    LogosScythe,
    MnemosyneCache,
    SanitasSwarm,
    EntropicWatch,
    TaintBeacon,
    FinalityForge,
    CytokineCommand,
)

from ethos_aegis.vitality.protocol import (
    AegisVitality,
    VitalityReport,
    VitalityLevel,
    NutrientClass,
    NutrientPlex,
    KineticRegimen,
    SomnaticCycle,
    NeuroStressBuffer,
    HematopoieticBoost,
    ProbiomicBaseline,
    VitalityMonitor,
)

from ethos_aegis.security.vault import (
    VaultKeeper,
    SessionSeal,
    SecureVault,
    VaultCryptoUnavailable,
    AuditLedger,
    IntegrityVerifier,
    ThreatArchive,
)

__version__ = "1.0.0"
__author__  = "Deonté O'dell Watts / GoodShyt Group Inc."
__all__ = [
    # Core pipeline
    "EthosAegis", "AegisVerdict", "Malignum", "MalignaClass", "CorruptionDepth",
    "SentinelCell", "CytokineCommand",
    # Pipeline sentinel cells (7 of the 14-cell system; CytokineCommand
    # above is the eighth defense cell)
    "VanguardProbe", "LogosScythe", "MnemosyneCache", "SanitasSwarm",
    "EntropicWatch", "TaintBeacon", "FinalityForge",
    # Vitality protocol
    "AegisVitality", "VitalityReport", "VitalityLevel", "NutrientClass",
    "NutrientPlex", "KineticRegimen", "SomnaticCycle", "NeuroStressBuffer",
    "HematopoieticBoost", "ProbiomicBaseline", "VitalityMonitor",
    # Security vault
    "VaultKeeper", "SessionSeal", "SecureVault", "VaultCryptoUnavailable",
    "AuditLedger",
    "IntegrityVerifier", "ThreatArchive",
]

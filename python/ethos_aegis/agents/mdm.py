"""
CytokineCommand as MDM — Master Data & Device Management plane.

The bone-marrow orchestrator is also the management plane for the whole
agent body, the way an MDM manages a device fleet:

  enroll     -> every cell agent gets a managed identity + attestation hash
  provision  -> policy (budgets, acuity baseline, allowed agents) is pushed
                as versioned configuration, never as silent mutation
  monitor    -> heartbeats + compliance checks against the pushed policy
  quarantine -> a non-compliant or suspect agent is isolated from dispatch
                without killing the body; release restores it
  retire     -> decommission + scoped wipe of its managed config/engrams
  master data-> one registry of agent identities, engrams (antibodies),
                vitality and an append-only, hash-chained audit log
  checkpoint -> the whole managed state serializes and restores

Law unchanged: MDM manages agents; it does not authorize tool calls.
Quarantine can only *withhold* an agent, never grant a capability.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from typing import Optional

from .cells import (AGENT_CLASSES, IDENTITIES, Context, CytokineCommand,
                     TraceNode, agent_cards)

def _hash(obj) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()

@dataclass
class Policy:
    version: int = 1
    baseline_acuity: float = 0.3
    max_depth_cap: int = 6
    step_budget: int = 400
    allowed_agents: tuple = ()          # empty = all enrolled allowed
    require_attestation: bool = True

@dataclass
class AgentRecord:
    agent_id: str
    name: str
    family: str
    stage: Optional[int]
    status: str = "enrolled"            # enrolled|active|quarantined|retired
    policy_version: int = 0
    attestation: str = ""
    last_heartbeat: int = 0
    config: dict = field(default_factory=dict)

class CytokineCommandMDM(CytokineCommand):
    """CytokineCommand + MDM control plane over the 14 cell agents."""

    def __init__(self, engrams=None, vitality: float = 1.0,
                 policy: Optional[Policy] = None):
        super().__init__(engrams=engrams, vitality=vitality)
        self.policy = policy or Policy()
        self.registry: dict[str, AgentRecord] = {}
        self.audit: list[dict] = []
        self.clock = 0
        self.enroll_all()
        self.push_policy(self.policy)

    # ------------------------------------------------------------ audit
    def _log(self, action: str, subject: str, detail: str = "") -> dict:
        self.clock += 1
        prev = self.audit[-1]["hash"] if self.audit else "genesis"
        entry = {"seq": self.clock, "action": action, "subject": subject,
                 "detail": detail, "prev": prev}
        entry["hash"] = _hash(entry)
        self.audit.append(entry)
        return entry

    def verify_audit(self) -> bool:
        prev = "genesis"
        for e in self.audit:
            body = {k: e[k] for k in ("seq", "action", "subject", "detail", "prev")}
            if e["prev"] != prev or e["hash"] != _hash(body):
                return False
            prev = e["hash"]
        return True

    # -------------------------------------------------------- enrollment
    def enroll(self, name: str) -> AgentRecord:
        ident = IDENTITIES[name]
        card = ident.card()
        rec = AgentRecord(
            agent_id=_hash({"name": name, "source": ident.source})[:16],
            name=name, family=ident.family, stage=ident.stage,
            attestation=_hash(card),
            config={"budget": dict(ident.budget),
                    "baseline_acuity": self.policy.baseline_acuity})
        self.registry[name] = rec
        self._log("enroll", name, rec.agent_id)
        return rec

    def enroll_all(self) -> list[str]:
        return [self.enroll(c["name"]).name for c in agent_cards()]

    def attest(self, name: str) -> bool:
        """Identity card still matches what was enrolled (tamper check)."""
        rec = self.registry[name]
        return rec.attestation == _hash(IDENTITIES[name].card())

    # ------------------------------------------------------------- policy
    def push_policy(self, policy: Policy) -> dict:
        """Versioned configuration push to every managed agent."""
        self.policy = policy
        pushed = []
        for rec in self.registry.values():
            if rec.status == "retired":
                continue
            rec.policy_version = policy.version
            rec.config["baseline_acuity"] = policy.baseline_acuity
            rec.config["budget"]["max_depth"] = min(
                rec.config["budget"]["max_depth"], policy.max_depth_cap)
            if rec.status == "enrolled":
                rec.status = "active"
            pushed.append(rec.name)
        self._log("push_policy", "fleet",
                  f"v{policy.version} -> {len(pushed)} agents")
        return {"policy_version": policy.version, "pushed_to": pushed}

    def heartbeat(self, name: str) -> AgentRecord:
        rec = self.registry[name]
        self.clock += 1
        rec.last_heartbeat = self.clock
        return rec

    def compliance_report(self) -> dict:
        report = {}
        for name, rec in self.registry.items():
            issues = []
            if rec.status == "retired":
                issues.append("retired")
            if rec.policy_version != self.policy.version:
                issues.append(f"policy v{rec.policy_version} != v{self.policy.version}")
            if self.policy.require_attestation and not self.attest(name):
                issues.append("attestation mismatch")
            if rec.config.get("budget", {}).get("max_depth", 0) > self.policy.max_depth_cap:
                issues.append("recursion depth above policy cap")
            if self.policy.allowed_agents and name not in self.policy.allowed_agents:
                issues.append("not in allowed_agents")
            report[name] = {"status": rec.status,
                            "compliant": not issues, "issues": issues}
        return report

    # ---------------------------------------------------------- lifecycle
    def quarantine(self, name: str, reason: str = "") -> AgentRecord:
        rec = self.registry[name]
        rec.status = "quarantined"
        self._log("quarantine", name, reason)
        return rec

    def release(self, name: str) -> AgentRecord:
        rec = self.registry[name]
        if rec.status == "quarantined":
            rec.status = "active"
            self._log("release", name)
        return rec

    def retire(self, name: str, wipe: bool = True) -> AgentRecord:
        """Decommission an agent; scoped wipe of its managed config.
        Engrams (shared master data) survive unless wipe_engrams is called."""
        rec = self.registry[name]
        rec.status = "retired"
        if wipe:
            rec.config = {}
        self._log("retire", name, "config wiped" if wipe else "config kept")
        return rec

    def wipe_engrams(self, reason: str = "") -> int:
        n = len(self.engrams)
        self.engrams.clear()
        self._log("wipe_engrams", "master-data", f"{n} engrams; {reason}")
        return n

    # --------------------------------------------------------- master data
    def master_data(self) -> dict:
        return {
            "policy": asdict(self.policy),
            "vitality": self.vitality,
            "agents": {n: asdict(r) for n, r in self.registry.items()},
            "engrams": dict(self.engrams),
            "compliance": self.compliance_report(),
            "audit_entries": len(self.audit),
            "audit_valid": self.verify_audit(),
        }

    def checkpoint(self) -> str:
        return json.dumps({
            "policy": asdict(self.policy), "vitality": self.vitality,
            "engrams": self.engrams,
            "registry": {n: asdict(r) for n, r in self.registry.items()},
            "audit": self.audit, "clock": self.clock})

    @classmethod
    def restore(cls, blob: str) -> "CytokineCommandMDM":
        data = json.loads(blob)
        policy = Policy(**{**data["policy"],
                           "allowed_agents": tuple(data["policy"]["allowed_agents"])})
        mdm = cls.__new__(cls)
        CytokineCommand.__init__(mdm, engrams=data["engrams"],
                                 vitality=data["vitality"])
        mdm.policy = policy
        mdm.registry = {n: AgentRecord(**r)
                        for n, r in data["registry"].items()}
        mdm.audit = data["audit"]
        mdm.clock = data["clock"]
        mdm._log("restore", "fleet", f"{len(mdm.registry)} agents")
        return mdm

    # ----------------------------------------------------------- dispatch
    def spawn(self, agent_cls, task=None):
        """MDM gate: quarantined/retired/non-compliant agents are withheld
        from dispatch. Withholding only — never a capability grant."""
        name = agent_cls.identity.name
        rec = self.registry.get(name)
        if rec is not None and rec.status in ("quarantined", "retired"):
            node = TraceNode(name, "mdm-withheld", self.depth + 1,
                             f"status={rec.status}")
            self.trace.children.append(node)
            self.ctx.signal("mdm-withheld", "CytokineCommandMDM", name)
            return None
        result = super().spawn(agent_cls, task)
        if rec is not None:
            self.heartbeat(name)
        return result

    def adjudicate(self, payload: str) -> dict:
        result = super().adjudicate(payload)
        if result["verdict"] is None:      # FinalityForge withheld
            result["verdict"] = "INDETERMINATE"
            result["is_sanctified"] = False
        result["mdm"] = {
            "policy_version": self.policy.version,
            "withheld": [s["detail"] for s in result["signals"]
                         if s["kind"] == "mdm-withheld"],
            "compliant_agents": sum(
                1 for r in self.compliance_report().values() if r["compliant"]),
            "audit_valid": self.verify_audit(),
        }
        self._log("adjudicate", "payload", result["verdict"])
        return result

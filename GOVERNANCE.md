# Governance

This document describes who is responsible for Ethos Aegis, how decisions are made, and how someone can take on a larger role in the project. It is intentionally simple: Ethos Aegis is a small, single-maintainer project today, and this page says so plainly rather than implying a larger organization behind it.

## Roles

### Maintainer

The maintainer is responsible for the direction of the project, reviewing and merging pull requests, cutting releases, triaging issues, and making final decisions when contributors disagree.

- **Deonte Watts** ([@DeontewattsV1](https://github.com/DeontewattsV1)) is currently the sole maintainer of Ethos Aegis.

Because there is only one maintainer, reviews and releases depend on one person's availability. Response times may vary, and that is a known limitation of the project at its current size.

### Contributors

Anyone who opens an issue, proposes a change, improves documentation, or helps answer questions is a contributor. Contributors do not need permission to get started: open an issue to discuss an idea, or open a pull request for a change that is ready for review. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to propose changes, including the Developer Certificate of Origin sign-off required on commits.

Contributors are expected to follow the project's [Code of Conduct](CODE_OF_CONDUCT.md).

### Security contact

Security reports are handled by the maintainer. Please report vulnerabilities privately through [GitHub Security Advisories](https://github.com/DeontewattsV1/Ethos-Aegis-/security/advisories/new) or by email to deonte@goodshyt.fun, as described in [SECURITY.md](SECURITY.md). Please do not open a public issue for a suspected vulnerability.

## How decisions are made

Day-to-day decisions are made in the open, in GitHub issues and pull requests:

1. A change is proposed as an issue or a pull request, with enough context to explain the problem it solves.
2. Discussion happens on that issue or pull request. Anyone is welcome to comment, ask questions, or suggest alternatives.
3. The maintainer reviews the proposal, checks that automated tests and other required checks pass, and decides whether to merge, request changes, or decline it. When a proposal is declined, the maintainer should explain why on the thread.
4. Merged changes land on `main` through pull requests; `main` is protected and direct pushes are not used for project changes.

For larger changes — new public APIs, breaking changes, new runtime dependencies, or changes to the security posture of the project — open an issue first so the approach can be agreed before significant work is done. Security-sensitive decisions may be discussed privately with the reporter until a fix is ready, after which the outcome is published as a security advisory (see [docs/security/ADVISORIES.md](docs/security/ADVISORIES.md)).

## How roles change

Roles are earned through sustained, constructive participation, not granted on request alone.

- A contributor who has landed several quality changes, helps review other people's work, and shows good judgment about the project's scope and security goals may be invited by the maintainer to become a maintainer, with write access to the repository.
- The invitation, and the new maintainer's acceptance, are recorded in a pull request that updates this document, so the current list of maintainers is always the one published here.
- A maintainer may step down at any time by opening a pull request that removes themselves from this document; their repository access is then reduced to match. A maintainer who has been inactive for an extended period may likewise be moved to an emeritus mention here, after a reasonable attempt to contact them, so that this page never lists people who are no longer actually maintaining the project.
- If the sole maintainer ever becomes unable to continue, the intent is to hand the project to an active contributor who is willing to take it on, and to record that handover in this document before access changes hands.

Changes to this governance document follow the same process as any other change: propose them in a pull request, discuss them in the open, and merge them once the maintainer approves.

## Escalated permissions review

Collaborators are reviewed prior to granting escalated permissions
to sensitive resources, including write or admin access to the
repository, access to secrets, release publishing, and security
advisory handling. The review considers the person's contribution
history, identity verification, MFA enrollment, and the least
privilege needed for the role. Grants, changes, and removals of
escalated permissions are recorded, reviewed at least quarterly,
and revoked promptly when no longer needed.

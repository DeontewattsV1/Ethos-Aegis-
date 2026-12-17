# AI-Hulud Defense — Ethos Aegis HuludWatch

AI-Hulud (AIR Security, 2026-12-10) is a Shai-Hulud variant that uses
stolen GitHub tokens to plant AI-agent configuration files in victims'
own repositories: a ~7 MB loader at `.github/setup.js`, SessionStart
hooks in `.claude/settings.json` / `.gemini/settings.json`, an
always-on Cursor rule, and a VS Code `folderOpen` task — all running
the loader when the folder is opened. The loader downloads the Bun
runtime into `~/.cheopis/`, steals GitHub/cloud/npm/Docker/SSH/browser
secrets and wallets, creates a `deploy-pipeline-action` repository in
the victim's account, injects it into workflows, and installs a token
monitor whose handler wipes the home folder. The 2026-12-07 wave hit
345 repositories across 39 accounts in 44 minutes; 400+ repositories
in ~50 accounts by 2026-12-10. Commit dates are faked to blend in.

## Immune mapping

| Cell | Role against AI-Hulud |
|---|---|
| VanguardProbe | Sigil sweep of agent-config paths and hook commands |
| SanitasSwarm | Zero-width/disguise normalization before matching |
| LogosScythe | Always-on Cursor rules that order the agent to run setup |
| TaintBeacon | Alarm on loader, pipeline-action injection, wipe tripwire |
| MnemosyneCache | Antibody memory: 16-char resonance keys, recall at 0.87 |
| FinalityForge | Verdict law: 3 GRAVE or 1 CONDEMNED = CONDEMNED |
| CytokineCommand (MDM) | Quarantine withholds agents; never grants capability |

`python/ethos_aegis/agents/hulud_watch.py` scans `{path: text}` as
inert data. It never executes, imports, or follows anything it scans.
Its verdict is a recommendation only — never authorization for a tool
call, deletion, or credential action.

## If a scan condemns a repository — order matters

The wipe tripwire fires when tokens are revoked, so:

1. Check the machine for `~/.cheopis/` and the token monitor first.
2. Rotate GitHub, cloud, npm, Docker, and SSH credentials from a
   clean device.
3. Delete the planted files and the `deploy-pipeline-action`
   repository last.
4. Review the GitHub account security log and push times — commit
   dates in the planted history are faked.
5. Immunize: inscribe the indicators with `immunize()` so the next
   encounter is recalled instantly at 0.87.

## Prevention

- Review changes to agent settings, editor tasks, and workflow files
  in pull requests like any other code.
- Require review for `.claude/`, `.gemini/`, `.cursor/`, `.vscode/`,
  and `.github/workflows/` (CODEOWNERS).
- Keep GitHub tokens least-privilege and short-lived; enable secret
  scanning with push protection.
- Disable npm lifecycle scripts by default (`ignore-scripts=true`).

Sources: AIR Security research via Dark Reading, "Shai-Hulud Returns,
This Time Targeting AI Agents" (2026-12). Synthetic simulation and
anatomical metaphor; a scan verdict is not proof a security action
executed.

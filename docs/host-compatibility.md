# Host compatibility

Idea Refinery ships the same full refinement and implementation workflows for Codex, GitHub Copilot, Hermes, and Claude Code. The canonical sources are `refine-idea/` and `implement-refine-idea/`; run `python3 tools/sync_host_skills.py` to regenerate the portable `.agents/skills/` distribution and the Claude Code plugin skills under `plugins/idea-refinery/skills/`. Each generated folder bundles the deterministic runtime it needs (`pyproject.toml`, `src/`, `defaults/`, and `schemas/` for the full workflow), so a copied installation runs `uv run --project <copied-skill-directory> idea-refinery <command>` without a canonical checkout.

| Host | Discovery / install | Invocation | Spec Kit setup |
| --- | --- | --- | --- |
| Codex | Symlink canonical folders into `~/.codex/skills/` | `$refine-idea`, then `$implement-refine-idea` | `specify init --here --integration codex --integration-options="--skills"` |
| GitHub Copilot | Commit `.agents/skills/refine-idea` and `.agents/skills/implement-refine-idea` to the project, or copy both generated folders to `~/.copilot/skills/` | `/refine-idea`, then `/implement-refine-idea` | `specify init --here --integration copilot` |
| Hermes | Configure `.agents/skills/` as an external skill source, or copy each generated folder to `~/.hermes/skills/` | Invoke the matching slash skill | Preserve an existing integration; otherwise use `specify init --here --integration generic --integration-options="--commands-dir .agents/commands/"` |
| Claude Code | `claude plugin marketplace add nalinrajgupta/IdeaRefinery`, then `claude plugin install idea-refinery@idea-refinery`; toggle with `claude plugin enable` / `disable` | `/idea-refinery:refine-idea`, then `/idea-refinery:implement-refine-idea` (never invoked implicitly) | Preserve an existing integration; otherwise use `specify init --here --integration claude` |

Complete failure-safe personal installation, update, removal, refresh, and precedence commands are in the [setup guide](../setup.md).

## PowerShell

On Windows, inspect an existing integration without changing it:

```powershell
Test-Path -LiteralPath ".specify"
if (Test-Path -LiteralPath ".specify\integration.json") {
    Get-Content -LiteralPath ".specify\integration.json"
}
specify check
```

## POSIX shell

On POSIX-compatible systems:

```bash
test -d .specify && echo "Spec Kit already initialized"
test -f .specify/integration.json && sed -n '1,160p' .specify/integration.json
specify check
```

## Detect before initialization

If `.specify/` already exists, report its configured integration and preserve it. Do not overwrite or reinitialize it. If it is absent, explain the host-appropriate initialization command, the files it adds, and obtain explicit approval immediately before running it. Never use `--force` without the user's explicit approval.

## Capability and fallback rules

| Workflow gate | Codex | GitHub Copilot | Hermes |
| --- | --- | --- | --- |
| Skill discovery | Registered global skill | `.agents/skills` project skill | External source or `~/.hermes/skills` copy |
| Component skill | Use when available; otherwise local fallback | Use when available; otherwise local fallback | Use when available; otherwise local fallback |
| Independent review | Native delegation or sequential independent reviewer | Native delegation or sequential independent reviewer | Native delegation or sequential independent reviewer |
| Isolated implementation writes | Enforced boundary or sequential execution | Enforced boundary or sequential execution | Enforced boundary or sequential execution |
| Missing equivalent evidence | Block or degrade; never claim success | Block or degrade; never claim success | Block or degrade; never claim success |

Discovery of a skill does not guarantee that a host supplies every optional component. Each workflow inspects available skills, delegation, command support, and isolated write boundaries before its stages. A missing preferred component uses the documented equivalent local contract and records `composition: local-fallback`; it is never claimed as executed. When isolation is unavailable, implementation uses controller-applied patches or sequential execution. If equivalent evidence cannot be produced, the workflow blocks or returns a degraded verdict.

## Implementation continuity across hosts

Before any mutable implementation work, every host performs the same preflight: it identifies protected output paths and validator prerequisites, records exact-validator availability or equivalent evidence, and asks at most once for each normalized path/prerequisite authority category. The implementation controller then foreground-drives one completion checklist through tasks, reviews, objective in-scope review corrections, promotion, controller-state recording, convergence, hooks, and final verification. Progress updates do not end the invocation while an authorized routine item remains.

Only `missing-authority`, `material-decision`, and `external-state` can produce a blocked implementation verdict. Routine recovery—such as a write-set conflict, stale evidence, an invalid reviewer envelope, or an objective review correction—continues in the controller loop. The deterministic continuation validator is provider- and credential-independent; it validates replayable workflow state and does not invoke model providers, require their credentials, or run a background scheduler.

Continuation replay checklist items record their prerequisite item IDs in `dependencies` (a JSON list; omitted means no dependencies). References must exist and be acyclic; routine work must not depend directly or transitively on final verification. The sidecar advances dependencies first and invalidates only transitive dependent evidence, preserving independent slices. Record all applicable dependencies, including those of final verification; an `IMPLEMENTATION COMPLETE` verdict requires a `final-verification` gate. Material-decision blockers remain binding even if marked `derived`, and blocked results report any item IDs completed during that drive. Scoped grants persist in `granted_authorizations` independently of gate completion, including when a dependency blocks; replay resumes need not resupply accepted grants. Authorization and validator inputs must be non-string, non-mapping collections of non-empty strings.

The controller is the sole writer of `tasks.md`, `refinery-state.md`, and `implementation-state.md` on every host. Generated `.agents/skills/refine-idea` and `.agents/skills/implement-refine-idea` folders are distributions, not alternate sources: edit canonical `refine-idea` and `implement-refine-idea` folders and run the synchronization command below.

## Update, remove, and validate

Regenerate checked-in project skills after canonical changes. PowerShell:

```powershell
python tools\sync_host_skills.py
python tools\sync_host_skills.py --check
```

POSIX shell:

```bash
python3 tools/sync_host_skills.py
python3 tools/sync_host_skills.py --check
```

For copied Copilot or Hermes installs, replace each installed skill with its newly generated counterpart only after both sources validate. After verifying the new copies or links, remove any legacy `idea-refinery-full` and `idea-refinery-implement` entries from the same skills directory so both versions are not discoverable. The [setup guide](../setup.md) provides failure-safe PowerShell and POSIX procedures and the Codex link-upgrade commands. `tools/sync_host_skills.py --check` validates only the checked-in distribution. To remove an installation, delete only the copied or linked `refine-idea` and `implement-refine-idea` folders, never the repository or target feature artifacts.

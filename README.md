# Idea Refinery

Idea Refinery turns a rough product or engineering idea into an implementation-ready contract, then executes that contract through a separately authorized, test-driven workflow.

The repository provides two explicit-only workflows for Codex, GitHub Copilot, Hermes, and Claude Code (as a plugin):

| Skill | Use it when | Result |
| --- | --- | --- |
| `refine-idea` | You need to discover, review, clarify, plan, and task an idea | A ready or decision-blocked Spec Kit feature containing `spec.md`, `plan.md`, `tasks.md`, and `refinery-state.md` |
| `implement-refine-idea` | The active Idea Refinery feature is ready and you want application changes | Reviewed code and tests, completed task state, `implementation-state.md`, convergence, and fresh verification evidence |

The split is an authority boundary. Refinement may create and revise design artifacts but never application code. Implementation may change the code and tests required by the approved handoff but never silently change product scope or architecture.

Invocation syntax is host-specific: GitHub Copilot uses slash-prefixed skills, Codex uses dollar-prefixed skills, Hermes uses its configured slash-skill form, and Claude Code uses the plugin-namespaced `/idea-refinery:refine-idea` form.

## End-to-end lifecycle

```text
Rough idea
  -> refine-idea
       -> repository and Spec Kit setup
       -> Superpowers brainstorming
       -> Spec v1
       -> independent CEO + Product + Architect reviews
       -> synthesis and Spec v2
       -> clarification
       -> technical plan and tasks
       -> consistency analysis and bounded repair
       -> READY FOR IMPLEMENTATION
  -> separate user invocation
  -> implement-refine-idea
       -> readiness, traceability, protected-path, and validator preflight
       -> explicit completion checklist and foreground terminal-drive loop
       -> dependency-safe task waves
       -> isolated red-green-refactor workers
       -> independent wave review
       -> Spec Kit convergence
       -> fresh final verification
       -> IMPLEMENTATION COMPLETE
  -> optional gstack review / ship workflow
```

Use the architecture documents for the exact stage boundaries:

- [Full refinement architecture](refine-idea/ARCHITECTURE.md)
- [Implementation architecture](implement-refine-idea/ARCHITECTURE.md)
- [Repository and file structure](RepoStructure.md)
- [Host compatibility and installation](docs/host-compatibility.md)

## Prerequisites

For refinement:

- Codex, GitHub Copilot CLI, Hermes, or Claude Code with skill support
- Superpowers `brainstorming`
- gstack `plan-ceo-review` and `plan-eng-review`
- Spec Kit's `specify` CLI and repository-local `speckit-*` skills

If the target repository is not a Spec Kit project, `refine-idea` explains the host-specific initialization and requests approval before running it. For GitHub Copilot:

```bash
specify init --here --integration copilot
```

Preserve any existing `.specify/` configuration; initialize only when that directory is absent.

For implementation, the active feature must have:

- `spec.md`, `plan.md`, `tasks.md`, and `refinery-state.md`;
- a `ready-for-implementation` or explicitly waived `ready-for-implementation-degraded` verdict;
- no unresolved material decision or blocker/critical/high finding;
- complete requirement-to-task traceability.

The implementation skill prefers Superpowers subagent, TDD, debugging, review, and verification components. When one is unavailable, it records `composition: local-fallback` and applies the same evidence gates locally. Missing optional composition never relaxes readiness, isolation, review, or verification.

## GitHub Copilot quick start

This checkout already contains the repository-local skills:

- `.agents/skills/refine-idea`
- `.agents/skills/implement-refine-idea`

Open GitHub Copilot CLI in the repository and refresh discovery if the skills were added after the session started:

```text
/skills reload
```

Start refinement with:

```text
/refine-idea <idea>
```

A successful refinement creates `spec.md`, `plan.md`, `tasks.md`, and `refinery-state.md` under the active feature directory and finishes with `READY FOR IMPLEMENTATION`, a degraded readiness verdict, or a decision blocker.

Implementation requires a separate authorization:

```text
/implement-refine-idea
```

For personal installation across repositories, safe update/removal commands, project-local precedence, and Windows PowerShell or POSIX shell instructions, follow [Setup and tryout](setup.md). Cross-host capability and Spec Kit preservation rules remain in [Host compatibility and installation](docs/host-compatibility.md).

The generated skill descriptions retain dollar-prefixed explicit-invocation wording for compatibility with other hosts. In GitHub Copilot CLI, use the slash-prefixed commands shown above.

## Try refinement in one session

You can test the checkout without changing global skill registration. Start Codex in the repository whose idea you want to refine and explicitly point it at the local skill source:

```bash
codex --cd /absolute/path/to/target-repository \
  "Read and follow /absolute/path/to/IdeaRefinery/refine-idea/SKILL.md. Refine this idea: <describe your idea>"
```

This direct-file form does not depend on `$refine-idea` already being globally discoverable. The workflow first inspects the target repository, then asks for approval before initialization or artifact writes.

Expected result:

```text
target-repository/specs/<feature-id>/
├── spec.md
├── plan.md
├── tasks.md
└── refinery-state.md
```

The final verdict is `READY FOR IMPLEMENTATION`, `READY FOR IMPLEMENTATION — DEGRADED`, or `BLOCKED ON DECISION`.

## Try implementation in a later session

Starting implementation in a fresh session reduces stale context and makes the authority transition explicit:

```bash
codex --cd /absolute/path/to/target-repository \
  "Read and follow /absolute/path/to/IdeaRefinery/implement-refine-idea/SKILL.md. Implement the active ready Idea Refinery feature."
```

The skill validates the handoff again, performs protected-path and validator preflight before mutable work, records one explicit completion checklist, schedules at most three safely isolated workers, obtains independent review, automatically corrects objective in-scope findings, runs up to two convergence implementation cycles, and performs fresh final verification. Progress messages do not end the invocation while authorized checklist work remains.

To test the implementation skill itself against a fixture rather than a real application, follow [Spec 002's quickstart](specs/002-parallel-tdd-implementation/quickstart.md).

## Try both in the same session

Start with the refinement command above. After it returns `READY FOR IMPLEMENTATION`, explicitly authorize the second skill in a new message:

```text
Read and follow /absolute/path/to/IdeaRefinery/implement-refine-idea/SKILL.md.
Implement the active ready feature.
```

Do not combine both instructions into the initial prompt. The pause preserves the approval boundary between writing plans and changing application code.

## Install both skills globally

Global registration lets new Codex sessions invoke the skills by name:

```bash
REFINERY_REPO="/absolute/path/to/IdeaRefinery"
mkdir -p ~/.codex/skills
ln -sfn "$REFINERY_REPO/refine-idea" \
  ~/.codex/skills/refine-idea
ln -sfn "$REFINERY_REPO/implement-refine-idea" \
  ~/.codex/skills/implement-refine-idea
```

Verify both links:

```bash
readlink ~/.codex/skills/refine-idea
readlink ~/.codex/skills/implement-refine-idea
```

Start a new Codex session in the target project, then invoke:

```text
$refine-idea <describe your idea>
```

After the resulting handoff is ready, invoke separately:

```text
$implement-refine-idea
```

Existing Codex sessions may need restarting after skill links or instructions change. See [setup.md](setup.md) for updating, removing, and troubleshooting registrations.

## Claude Code plugin

Claude Code installs Idea Refinery as a plugin from this repository's marketplace. A plugin can be switched off and on with one command, so the skills are only in your session when you want them.

Add the marketplace and install the plugin (in a terminal, or as `/plugin ...` inside Claude Code):

```bash
claude plugin marketplace add nalinrajgupta/IdeaRefinery
claude plugin install idea-refinery@idea-refinery
```

Installing enables the plugin. To keep it off by default, disable it straight away:

```bash
claude plugin disable idea-refinery@idea-refinery
```

Enable it when you want to refine or implement an idea, and disable it again afterwards:

```bash
claude plugin enable idea-refinery@idea-refinery
claude plugin disable idea-refinery@idea-refinery
```

Inside a running session, use `/plugin` to toggle it from the **Installed** tab, then run `/reload-plugins` (or start a new session) so the change takes effect. `claude plugin list` shows whether it is currently enabled.

With the plugin enabled, invoke the namespaced skills:

```text
/idea-refinery:refine-idea <idea>
/idea-refinery:implement-refine-idea
```

Both plugin skills set `disable-model-invocation: true`, so Claude never starts them on its own, even while the plugin is enabled. Their descriptions keep the dollar-prefixed wording shared with other hosts; in Claude Code, use the slash commands above.

Update or remove the plugin:

```bash
claude plugin marketplace update idea-refinery
claude plugin update idea-refinery@idea-refinery
claude plugin uninstall idea-refinery@idea-refinery
```

To try a branch before it is merged, add the marketplace with a `#branch` suffix, for example `claude plugin marketplace add nalinrajgupta/IdeaRefinery#my-branch`; a plain `owner/repo` source reads the default branch. To try a local checkout, add its path instead: `claude plugin marketplace add /absolute/path/to/IdeaRefinery`. The plugin is defined in `.claude-plugin/marketplace.json` and `plugins/idea-refinery/`; its `skills/` folders are generated by `tools/sync_host_skills.py`.

## Architecture summary

### Refinement

`$refine-idea` combines an active-session controller with a deterministic Python sidecar. The controller owns dialogue, model roster capture, delegation, and all shared writes. The package under `refine-idea/src/idea_refinery/` owns versioned configuration, schemas, hashes, immutable run objects, coverage, repair checkpoints, readiness, and offline evaluation. It never invokes provider APIs or model CLIs.

The default reviewer roles are CEO `gpt-5.5`, Product `gpt-5.6-terra`, Architect `gpt-5.6-sol`, Eval `gpt-5.6-luna`, and Baseline `gpt-5.4`, with ordered fallbacks and effort rules in [the bundled configuration](refine-idea/defaults/config.yaml). Invocation overrides take precedence over repository config, which takes precedence over bundled defaults. Claude Code sessions cannot select these models; copy [`plugins/idea-refinery/companions/claude-reviewer-config.yaml`](plugins/idea-refinery/companions/claude-reviewer-config.yaml) to the target repository's `.idea-refinery/config.yaml` (see [setup](setup.md#claude-code-companion-skills-and-reviewer-models)).

### Implementation

`$implement-refine-idea` keeps the controller as the only writer of shared task and state artifacts. It performs preflight for protected output paths and validator prerequisites before mutable work, asks at most once per required authority category, and drives one explicit completion checklist through task execution, review, objective correction, promotion, convergence, state recording, and final evidence. It derives conservative write sets, requires host-enforced isolation for parallel edits, caps waves at three workers, binds implementation to recorded baseline/red/green/refactor evidence, and requires a different read-only reviewer before task promotion. `$speckit-converge` detects omitted work after the planned tasks complete; gstack `$review` remains an optional pre-landing concern.

The continuation validator in `refine-idea` is deterministic and provider- and credential-independent. It validates checklist transitions and replay evidence only; it does not call model providers or act as a background monitor/scheduler.

## Develop and validate

Run the deterministic full-runtime suite:

```bash
uv run --project refine-idea --extra dev pytest -q
```

Inspect deterministic CLI commands:

```bash
uv run --project refine-idea idea-refinery --help
```

After canonical skill edits, synchronize the generated Copilot/Hermes distribution and the Claude Code plugin skills, then validate the implementation skill structure with Codex's Skill Creator validator:

```bash
python3 tools/sync_host_skills.py
python3 tools/sync_host_skills.py --check
python3 /absolute/path/to/skill-creator/scripts/quick_validate.py \
  implement-refine-idea
```

The GitHub workflow currently runs deterministic tests for changes under `refine-idea/`, Spec 001, and the workflow file. Documentation-only and implementation-skill changes still need local validation.

## Safety boundaries

Neither skill commits, pushes, opens pull requests, merges, deploys, creates issues, or performs destructive cleanup unless the user separately requests a workflow with that authority.

- `$refine-idea` asks before Spec Kit initialization or artifact mutation where required.
- `$implement-refine-idea` continues through routine recovery (including objective review correction, scheduling repair, and replacement review) and blocks only on missing authority, material decisions, or external-state verification failures.
- Review workers are read-only; shared state remains controller-owned.
- Existing unrelated user changes are preserved.

## Documentation map

| Document | Reader goal |
| --- | --- |
| [Full refinement architecture](refine-idea/ARCHITECTURE.md) | Understand stages, reviewer roles, state, repair, and readiness |
| [Implementation architecture](implement-refine-idea/ARCHITECTURE.md) | Understand scheduling, isolation, TDD, review, convergence, and completion |
| [Repository structure](RepoStructure.md) | Find source, generated artifacts, configuration, tests, and use cases |
| [Setup and tryout](setup.md) | Install, update, remove, or test both skills |
| [Claude Code plugin](plugins/idea-refinery/README.md) | Install the plugin and toggle it on or off |
| [Full skill entrypoint](refine-idea/SKILL.md) | Read the normative refinement instructions |
| [Implementation skill entrypoint](implement-refine-idea/SKILL.md) | Read the normative implementation instructions |
| [Full orchestration contract](refine-idea/references/orchestration-contract.md) | Audit refinement finding/readiness rules |
| [Implementation orchestration contract](implement-refine-idea/references/orchestration-contract.md) | Audit worker, evidence, review, and recovery rules |
| [Spec 001](specs/001-refinery-quality-orchestration/spec.md) | See requirements for the full deterministic runtime |
| [Spec 002](specs/002-parallel-tdd-implementation/spec.md) | See requirements for the implementation skill |

## Troubleshooting

- **Copilot skill name is not recognized**: run `/skills reload`, use `/skills` to inspect the active skill source, and restart the session if the catalog remains stale. A project-local `.agents/skills` copy takes precedence over a personal copy.
- **Copilot shows dollar-prefixed wording**: the description is shared with other hosts; invoke `/refine-idea` or `/implement-refine-idea` in Copilot CLI.
- **Claude Code does not show `/idea-refinery:refine-idea`**: run `claude plugin list` to check that the plugin is installed and enabled, then run `/reload-plugins` or start a new session. Claude never invokes the plugin skills implicitly; type the slash command.
- **Codex skill name is not recognized**: verify both `readlink` commands, then start a new Codex session.
- **Refinement cannot locate Spec Kit**: install `specify`; allow `$refine-idea` to initialize the target only after reviewing its proposed changes.
- **Implementation rejects the feature**: inspect `refinery-state.md` for the verdict, open decisions, unresolved high-severity findings, and missing traceability.
- **Superpowers implementation components are absent**: the skill should record local fallback composition; it must not claim those components ran.
- **`uv` cannot write its cache in a sandbox**: run validation in an environment where the project cache is writable or approve the narrowly scoped cache access.

## Automatic pull request documentation

The `Update pull request documentation` GitHub Actions workflow uses Copilot CLI to update the existing user-facing docs when a non-draft pull request from a branch in this repository targets `main`. It commits to that branch only when documentation changes are staged, so review the bot's commit alongside the rest of the pull request. Fork pull requests are skipped, as are runs whose head commit matches the workflow's documentation-bot author and commit subject. The workflow does not edit feature records under `specs/`.

To enable it, configure these repository settings:

1. Create a fine-grained personal access token for a user with Copilot access, granting the account-level **Copilot Requests** permission, and save it as the Actions secret `COPILOT_DOCS_TOKEN`. Copilot usage is billed to that user's entitlement.
2. Install a GitHub App on this repository with **Contents: Read and write** permission. Save its app ID as the Actions variable `DOCS_BOT_APP_ID` and its private key as the Actions secret `DOCS_BOT_PRIVATE_KEY`. The app must be allowed to push to PR branches by any applicable branch rules. Its token causes the documentation commit to trigger normal PR checks.
3. Enable Actions and Copilot CLI access under applicable account or organization policies. Pull requests can contain instructions in their content; only enable automatic writes for contributors trusted to modify branches in this repository.

The workflow checks for whitespace errors before committing. A concurrent push causes the bot's non-force push to fail rather than overwrite newer commits; the new commit triggers another run. Copilot can make mistakes, so review its changes. See [Copilot CLI authentication](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/authenticate-copilot-cli) and [GitHub App authentication in Actions](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/making-authenticated-api-requests-with-a-github-app-in-a-github-actions-workflow).

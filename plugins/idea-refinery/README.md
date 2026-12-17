# Idea Refinery plugin for Claude Code

This plugin packages the two explicit-only Idea Refinery workflows as Claude Code skills:

| Skill | Invoke with | Result |
| --- | --- | --- |
| `refine-idea` | `/idea-refinery:refine-idea <idea>` | A ready or decision-blocked Spec Kit feature with `spec.md`, `plan.md`, `tasks.md`, and `refinery-state.md` |
| `implement-refine-idea` | `/idea-refinery:implement-refine-idea` | Reviewed code and tests for the active ready feature, plus `implementation-state.md` |

Both skills set `disable-model-invocation: true`, so Claude never starts them on its own, even while the plugin is enabled. They run only when you type the slash command.

The `skills/` folders are generated from the canonical `refine-idea/` and `implement-refine-idea/` folders at the repository root. Do not edit them here; edit the canonical source and run `python3 tools/sync_host_skills.py`.

`companions/` holds Claude Code setup helpers: `install-gstack-plugin.sh` installs gstack as a toggleable local plugin with no global hooks, and `claude-reviewer-config.yaml` is a reviewer roster that uses Claude models. See [companion skills and reviewer models](../../setup.md#claude-code-companion-skills-and-reviewer-models).

Installation, enable/disable, update, and removal instructions are in the repository [README](../../README.md#claude-code-plugin) and [setup guide](../../setup.md#claude-code-plugin).

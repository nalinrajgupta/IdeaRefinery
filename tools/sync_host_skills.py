#!/usr/bin/env python3
"""Synchronize portable Idea Refinery skill distributions.

GitHub Copilot can discover repository skills in ``.agents/skills``. Hermes
can use that directory as an external skill source or receive a copied skill
directory. Claude Code installs ``plugins/idea-refinery`` as a plugin from the
repository marketplace; its skill copies additionally carry
``disable-model-invocation: true`` so Claude never loads them implicitly.  The generated directories intentionally contain the canonical
instruction body, its relative support documents, and the deterministic runtime
assets so a copied installation executes the same complete workflow without a
canonical repository checkout.
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
import tempfile
import re
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("refine-idea", "implement-refine-idea")
LEGACY_SKILLS = ("idea-refinery-full", "idea-refinery-implement")
GENERATED_MARKER = "<!-- Generated from {source}; do not edit this copy. -->\n"
# Assets a copied installation needs to run the deterministic adapter without a
# canonical repository checkout.
RUNTIME_ASSETS = {
    "refine-idea": ("src", "defaults", "schemas", "pyproject.toml", "uv.lock"),
    "implement-refine-idea": (),
}
IGNORED_RUNTIME_FILES = shutil.ignore_patterns("__pycache__", "*.pyc")
# Claude Code plugin distribution. Skills live under the plugin's ``skills/``
# directory; the plugin manifest itself is maintained by hand.
CLAUDE_PLUGIN_ROOT = Path("plugins") / "idea-refinery"
CLAUDE_FRONTMATTER = ("disable-model-invocation: true\n",)


def distribution_targets(repository_root: Path = REPOSITORY_ROOT) -> tuple[tuple[Path, tuple[str, ...]], ...]:
    """Return each generated skill root with the frontmatter lines it adds."""

    return (
        (repository_root / ".agents" / "skills", ()),
        (repository_root / CLAUDE_PLUGIN_ROOT / "skills", CLAUDE_FRONTMATTER),
    )


def rendered_skill(
    source: Path,
    repository_root: Path = REPOSITORY_ROOT,
    extra_frontmatter: tuple[str, ...] = (),
) -> str:
    """Return a canonical skill body with an auditable generation marker.

    *extra_frontmatter* lines are appended to the YAML frontmatter for hosts
    that need additional, host-specific keys.
    """

    lines = source.read_text(encoding="utf-8").splitlines(keepends=True)
    try:
        frontmatter_end = lines.index("---\n", 1)
    except ValueError as error:
        raise ValueError(f"{source} has no closed YAML frontmatter") from error

    source_path = source.relative_to(repository_root).as_posix()
    return "".join(
        lines[:frontmatter_end]
        + list(extra_frontmatter)
        + lines[frontmatter_end : frontmatter_end + 1]
        + [GENERATED_MARKER.format(source=source_path)]
        + lines[frontmatter_end + 1 :]
    )


def validate_relative_links(skill_root: Path) -> None:
    """Reject missing local Markdown targets before publishing a skill."""

    for markdown in skill_root.rglob("*.md"):
        for target in re.findall(r"\[[^]]+\]\(([^)#]+)(?:#[^)]+)?\)", markdown.read_text(encoding="utf-8")):
            if "://" not in target and not (markdown.parent / target).resolve().exists():
                raise ValueError(f"missing local reference {target!r} from {markdown}")


def write_distribution(
    destination_root: Path,
    repository_root: Path = REPOSITORY_ROOT,
    extra_frontmatter: tuple[str, ...] = (),
) -> None:
    """Create a self-contained project-skill distribution below *destination_root*."""

    for skill_name in SKILLS:
        source_dir = repository_root / skill_name
        source_skill = source_dir / "SKILL.md"
        destination_dir = destination_root / skill_name
        destination_dir.mkdir(parents=True, exist_ok=True)
        (destination_dir / "SKILL.md").write_text(
            rendered_skill(source_skill, repository_root, extra_frontmatter),
            encoding="utf-8",
        )

        source_references = source_dir / "references"
        if source_references.is_dir():
            shutil.copytree(
                source_references,
                destination_dir / "references",
                dirs_exist_ok=True,
            )

        for asset_name in RUNTIME_ASSETS[skill_name]:
            source_asset = source_dir / asset_name
            destination_asset = destination_dir / asset_name
            if source_asset.is_dir():
                shutil.copytree(
                    source_asset,
                    destination_asset,
                    dirs_exist_ok=True,
                    ignore=IGNORED_RUNTIME_FILES,
                )
            elif source_asset.is_file():
                shutil.copy2(source_asset, destination_asset)
            else:
                raise ValueError(f"missing runtime asset {asset_name!r} in {source_dir}")

        validate_relative_links(destination_dir)


def distributions_match(expected: Path, actual: Path) -> bool:
    """Compare generated files byte-for-byte without treating cache files as input."""

    if not expected.is_dir() or not actual.is_dir():
        return False

    comparison = filecmp.dircmp(expected, actual)
    if comparison.left_only or comparison.right_only or comparison.common_funny:
        return False
    if any(
        not filecmp.cmp(expected / name, actual / name, shallow=False)
        for name in comparison.common_files
    ):
        return False
    return all(
        distributions_match(expected / name, actual / name)
        for name in comparison.common_dirs
    )


def remove_legacy_distributions(destination_root: Path) -> None:
    """Remove distributions published under retired skill identifiers."""

    for skill_name in LEGACY_SKILLS:
        destination = destination_root / skill_name
        if destination.exists():
            shutil.rmtree(destination)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the committed distribution without modifying it",
    )
    args = parser.parse_args(argv)

    for distribution_root, extra_frontmatter in distribution_targets():
        with tempfile.TemporaryDirectory(prefix="idea-refinery-skills-") as temporary:
            expected_root = Path(temporary)
            try:
                write_distribution(expected_root, REPOSITORY_ROOT, extra_frontmatter)
            except ValueError as error:
                print(error, file=sys.stderr)
                return 1

            relative_root = distribution_root.relative_to(REPOSITORY_ROOT)
            if args.check:
                for skill_name in LEGACY_SKILLS:
                    if (distribution_root / skill_name).exists():
                        print(
                            f"retired generated skill remains: {relative_root / skill_name}",
                            file=sys.stderr,
                        )
                        return 1
                for skill_name in SKILLS:
                    if not distributions_match(
                        expected_root / skill_name, distribution_root / skill_name
                    ):
                        print(
                            f"stale or missing generated skill: {relative_root / skill_name}",
                            file=sys.stderr,
                        )
                        return 1
                continue

            remove_legacy_distributions(distribution_root)
            for skill_name in SKILLS:
                destination = distribution_root / skill_name
                if destination.exists():
                    shutil.rmtree(destination)
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(expected_root / skill_name, destination)
                print(f"synchronized {destination.relative_to(REPOSITORY_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

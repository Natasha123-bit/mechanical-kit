# Development notes (agents)

This repository is a portable skills-and-runtime kit. ZCode is the primary development tool; do not add Hermes- or vendor-specific paths, metadata, or tool names.

## Layout contract

- `skills/<name>/SKILL.md` is the single source of truth for skills. Keep frontmatter to `name`, `description`, `license`, `compatibility`; `name` must match the directory.
- `mdkit` is the PATH launcher; `mdkit.py` + `mdkit_paths.py` are the runtime. Use `mdkit_paths` for all user paths (`MDKIT_WORKSPACE`, `MDKIT_KB`, `MDKIT_BOOKS`, `MDKIT_CHROME`, `mdkit config`).
- `books/` and `dev/` are development-only evidence and history. Never reference them from install or release paths; the release builder excludes them.
- Public files must not contain absolute home paths, the old agent home directory, personal project names, vendor-specific frontmatter, private blocks, or agent-specific tool syntax.

## Skill style

- `SKILL.md` is a task router, not a knowledge dump. Keep each entry under 4,500 characters. Put details in `references/` and tell the reader exactly when to read each file.
- Preserve normative numbers, formulas, GB/T values, commands and check thresholds. Remove dated anecdotes, duplicated passages and stale counts.
- Shared references should be concise imperative checklists; chapter knowledge (`references/design/chNN.md`, `references/handbook/chNN.md`) is data and is not rewritten casually.
- Use portable commands (`mdkit ...`) and variables (`$MDKIT_KB`, ...); no current-working-directory assumptions.

## Verification

Run before committing:

```bash
python3 tests/skill_lint.py
python3 tests/portability_check.py
bash tests/install_smoke.sh
python3 mdkit.py selftest
```

`selftest` runs all library assertions. For release work also run:

```bash
./scripts/build-release.sh --go /tmp/mechanical-kit-release
```

Installer tests must use a temporary `HOME`; never install into real Agent directories during automated checks.

## Version and release

- Version source of truth: `VERSION`. Sync `.zcode-plugin/plugin.json` and `CHANGELOG.md`.
- Commit locally in small steps. Do not push or force-push unless the user explicitly asks.
- Keep `books/` evidence on the development branch; build a clean release tree with `scripts/build-release.sh` for publishing. Never strip private history by rewriting main.

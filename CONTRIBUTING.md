# Contributing to Czech Toponymy for GeoGuessr

Contributions are welcome — especially new toponymic patterns, improved regexes, and sharper GeoGuessr regionguessing tips!

## Adding a New Pattern

All patterns live in [`config/patterns.yaml`](config/patterns.yaml).

1. Pick an existing category (`settlement_suffixes`, `medieval_colonization`, `germanic_borderland`, `prepositional_clauses`, `nature_landscape`) or propose a new one.
2. Add an entry with a unique `id`, valid Python & JS-compatible `regex`, optional `exclude_regex`, complete `en` and `cs` fields (`title`, `short_desc`, `geoguessr_tip`), and `examples_expected` (real Czech settlement names that must match).
3. Run the pipeline and test suite:
   ```bash
   uv sync
   uv run cz-toponymy all
   uv run pytest
   uv run ruff check .
   ```
4. Rebuild the interactive web app if you changed exported data or frontend code:
   ```bash
   npm --prefix web install
   npm --prefix web run typecheck
   npm --prefix web run build
   ```
5. Open a Pull Request on a dedicated branch (`feature/pattern-<slug>`).

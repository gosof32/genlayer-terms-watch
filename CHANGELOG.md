# Changelog

## v0.1.0 (2026-11-29): first release

- Contract `contracts/terms_watch.py` (GenVM `v0.2.16`): attests material changes to published policy pages through GenLayer consensus.
  - `register_watch` with a strict clause schema (`int`, `decimal`, `bool`, `enum`; hint, unit, options, `absent`, `tolerance`, `material`).
  - `snapshot` (anyone, 10-minute interval per watch). The leader and each validator fetch the page, the LLM sees only the hint sentences and returns value + verbatim quote, and contract code verifies the quote is on the page, derives the value from it, and rejects clauses the page contradicts.
  - Custom validator: same usability, identical material values (documented decimal tolerance only), leader quotes on the validator's page, identical status.
  - Statuses `BASELINE`, `UNCHANGED`, `MINOR_CHANGE`, `MATERIAL_CHANGE` (old → new per clause), `UNREADABLE`.
  - Owner-only `acknowledge` (re-baseline to a named snapshot), `update_watch`, `set_paused`, `transfer_watch`.
  - Views: `terms_unchanged_since`, `get_clause`, `get_changes`, `get_watch`, `list_watches`, `get_watches_of`, `get_history`, `get_latest`, `get_stats`, `get_limits`.
  - Bounded history (30 snapshots) and change log (40 events), deduplicated change events, `REVERTED` events.
- Tests: 229 direct-mode tests (`genlayer-test==0.29.2`) replaying four real policy pages captured 2026-11-29 (Steam Refunds, Gumroad pricing, GitHub Terms of Service, DuckDuckGo Privacy Policy).
- `genvm-lint check` (0.11.0): passes.
- Scripts: `check-sources.mjs` (read-only), `deploy-seed-studionet.mjs` (deploy + register + snapshot, resumable, `DRY_RUN=1` plan). Not run against a network.

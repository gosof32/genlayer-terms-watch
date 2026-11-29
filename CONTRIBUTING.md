# Contributing to Terms Watch

This repository holds one GenLayer Intelligent Contract (`contracts/terms_watch.py`), its
direct-mode tests, the real policy pages they replay, and optional scripts.

## Run the tests

You need Python 3.12.

```bash
pip install -r requirements-dev.txt   # genlayer-test 0.29.2, pytest, cloudpickle
pytest                                # runs tests/direct in direct mode, no node needed
pip install genvm-linter==0.11.0 && genvm-lint check contracts/terms_watch.py
```

## Add a policy page

1. Check that the policy text is in the HTML: `curl -A "Mozilla/5.0" <url>` must contain the
   sentences you want to watch outside `<script>` tags. Reject JavaScript-rendered pages and
   pages whose terms forbid automated access.
2. Pick hints: phrases that occur in each clause's sentence, don't contain the value, and appear
   only in sentences about that clause. `node scripts/check-sources.mjs` shows what they match.
3. Save the body in `tests/fixtures/` and record the URL, fetch time, values and sentences in
   `docs/sources.md`.
4. Add the schema and an honest model answer to `tests/direct/conftest.py`, and tests for the
   baseline (with `direct_vm.run_validator()`) and for a material change.
5. Optionally add it to `scripts/sources.mjs` so the seed script registers it.

## Pull requests

- Keep the contract header (`# v0.2.16` and the `Depends` line) unchanged.
- No `@staticmethod` / `@classmethod` in the contract class; helpers live at module level and
  every class method takes `self`.
- The model must never decide a value on its own: anything it returns has to be checked by
  contract code against the page.
- Add or update a direct test for every behaviour change.

# Contributing to Unslop: Growth Marketing

The most useful contribution is a pattern: one line of marketing copy that reads as slop and is not caught, or a clean line that is flagged by mistake. Open an issue with the line and the channel.

## Run the tests

```bash
python3 -m unittest discover -s tests
```

## Before you open a pull request

- Keep each pull request to one change, and say what it fixes.
- The scanner (`skills/unslop-growth-marketing/scripts/slop_scan.py`) uses only the Python standard library. Please keep it that way, and add a test with each new pattern.
- Remove client names, API keys and private data from anything you post.
- Report security problems through [SECURITY.md](SECURITY.md), not a public issue.

By contributing you agree that your work is released under this repository's [MIT license](LICENSE).

# Privacy

Unslop: Growth Marketing collects nothing.

- **No server, no account, no tracking.** The skill is text instructions plus one Python script. It has no backend, analytics, telemetry or API keys.
- **No network calls.** The scanner (`scripts/slop_scan.py`) uses only the Python standard library and never connects to the internet. A test in this repo fails the build if network modules are added.
- **No files written.** The scanner reads the file you give it and prints results. It creates no logs, caches or copies. Claude creates an output file only when you ask for one.
- **Where it runs.** In Claude Code, on your computer. In the Claude apps, in the private code sandbox for your conversation.
- **Your content.** What you share goes to Claude as part of your conversation and is handled under your own Claude account and privacy settings. Unslop sends it nowhere else.
- **Links.** Opened only with the tools you have connected, only when you share them, and only for that conversation. Unslop asks for the least access needed (View by default) and never asks for passwords.

Questions: open an issue at https://github.com/sproutsfyi/unslop-growth-marketing/issues

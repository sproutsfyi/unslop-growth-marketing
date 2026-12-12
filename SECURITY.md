# Security

## Design

- Standard library only: no third-party packages, so no supply-chain dependencies.
- No network access and no file writes in the scanner (enforced by tests).
- Input limits: 20 MB per file, 5 MB pasted text, 200 MB unpacked for Office files, compression-ratio and part-count checks against zip bombs.
- XML hardening: Office XML containing a DTD or entity declaration is refused (blocks XXE and entity-expansion attacks).
- Password-protected, legacy binary (.xls/.doc/.ppt), archive and binary files are refused with a plain message.
- Prompt-injection handling: text in files, links or hidden HTML comments that tries to instruct an AI is reported as a finding and never followed.
- Least privilege for links: View access by default; Edit only when the user asks for fixes in place, and only after they confirm.

## Reporting a vulnerability

Please open a private security advisory on GitHub (Security > Report a vulnerability) or an issue without sensitive details. We aim to reply within 5 business days.

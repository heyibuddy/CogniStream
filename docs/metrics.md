# Metric methodology

All metrics in this demo are **workflow proxies**, not direct measurements of cognition.

- Coding events: `code`, `commit`, `pull_request`, `debug`, `test`.
- Interruption events: `slack_message`, `meeting`, `code_review`, `ticket_update`.
- Context switch: a consecutive event pair for the same developer with a different source.
- Uninterrupted block: a coding-event sequence with adjacent coding events no more than 30 minutes apart. A non-coding event or a larger gap closes the block.
- Focus minutes: sum of the durations of coding events in qualifying blocks (at least 25 minutes).
- Focus ratio: focus minutes / total observed event duration.

The synthetic data generator intentionally creates variation across developers and days so charts are meaningful.

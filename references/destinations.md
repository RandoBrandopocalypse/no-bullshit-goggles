# Destinations: local only

The Incinerator is a **private local audit log**. Every rejected claim has
exactly one destination: the owner's own machine.

| What | Where it goes | Who sees it |
|---|---|---|
| Ledger event (`BURN`, `CHORUS_INC`, `STATUS_UPDATE`) | `incinerator.ledger_path` (default `.source-check/private/burn-ledger.tsv`, gitignored) | The owner |
| Local evidence snapshot (SHA-256, self-attested) | `incinerator.local_archive_dir` (default `.source-check/private/archives/`, gitignored) | The owner |
| Burn Card (private note, `<= 280` chars) | The owner's report and the ledger row | The owner |
| One-line summary | The bottom of the Source Check report | The owner |

There are no outside destinations. The skill and its scripts never post,
publish, share, report, email, or submit an entry to any third party, platform,
agency, or authority, and they ship no contact list or portal for doing so.
What the owner does with their own notes is their decision, made outside this
tool.

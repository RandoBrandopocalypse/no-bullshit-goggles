# Kiln Packet Template (`B4 MELTDOWN`)

> **Draft only. A human reviews and decides whether to file; the agent never files.** Not legal advice. Have a lawyer review any packet that names a third party before it is filed.

Regulators triage out rhetoric and emotional essays. A Kiln Packet is a cold,
numbered exhibit index capped at **350 words** (excluding URLs and hashes).

```text
KILN PACKET — <YYYY-MM-DD> — <EVENT_ID>
PRIMARY DESTINATION: <Agency Name & Portal URL>
STATUTORY / RULE NEXUS: <e.g., Apparent Unregistered Investment Solicitation>

1. ENTITY & SURFACE
   - Operating Name: <name>
   - Origin URL: <url>
   - Snapshot & Class: <archive_url OR local_sha256> (capture_method: <public | local>)
   - Syndication Footprint: <chorus_count> distinct domains observed

2. VERBATIM REPRESENTATION
   - Exact Quote: "<verbatim sentence verified in DOM>"
   - Funnel Placement: <e.g., landing page hero / checkout disclosure>
   - Observed (UTC): <ISO-8601 timestamp>

3. PRIMARY-SOURCE CONTRADICTION (S0 / S2)
   - Primary Artifact: <Statute / SEC Filing / FINRA Record / Fee Schedule>
   - Discrepancy: <One sentence stating the direct factual contradiction>

4. HARM MECHANISM & STANDING
   - Financial Exposure: <How a retail user loses principal, tax status, or fees>
   - Filer Standing: <written by the human filer in their own words; the agent leaves this blank>
   - Right-of-Reply Check: <"No correction or risk disclosure present as of <UTC timestamp>">

5. EXHIBIT INDEX
   - [E1] Origin Snapshot (<archive_url or SHA-256 digest>)
   - [E2] Contradicting Primary Artifact (<S0/S2 citation>)
   - [E3] Syndication Log (<reprint URLs if chorus_count > 1>)
```

## Hard Constraints
- Zero adjectives describing intent ("scammer," "fraudulent," "predatory").
- Explicitly state `capture_method: local` whenever a public archive was
  blocked so evidence provenance is transparent.

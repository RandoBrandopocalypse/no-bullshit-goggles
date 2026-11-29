# Regulatory & Platform Routing Destinations & Contacts

Route each `B3/B4` item to **one primary destination**. Secondary routing is
used only if the primary portal rejects jurisdiction.

| Misrepresentation Category | Primary Destination | Official Portal / Contact Endpoint | Required Exhibit |
|---|---|---|---|
| Deceptive marketing / consumer fraud | Federal Trade Commission (FTC) | `https://reportfraud.ftc.gov` | Verbatim claim, URL, date, financial harm |
| Bank, credit, card, or consumer loan | Consumer Financial Protection Bureau (CFPB) | `https://www.consumerfinance.gov/complaint/` | Entity, product, factual discrepancy (tracks company response) |
| Securities, unregistered advice, yield claims | U.S. Securities and Exchange Commission (SEC) | `https://www.sec.gov/tcr` (`tips.sec.gov`) | Solicitation quote, entity, S0/S2 contradiction |
| Broker-dealer or registered advisor conduct | Financial Industry Regulatory Authority (FINRA) | `https://www.finra.org/investors/need-help/file-a-complaint` | Firm/rep name, specific act, timestamps |
| Commodities, futures, or forex fraud | Commodity Futures Trading Commission (CFTC) | `https://www.cftc.gov/complaint` | Solicitation claim, entity, payment trail |
| In-state business / local consumer harm | State Attorney General | State AG Consumer Protection Division (`naag.org/find-my-ag/`) | Local nexus, solicitation, transaction/offer |
| Wire fraud / internet financial crime | FBI Internet Crime Complaint Center (IC3) | `https://www.ic3.gov` | Payment rails, account identifiers, trail |
| Fake rankings / undisclosed affiliate links | Affiliate Network & Site Host | Network Compliance / Domain Registrar Abuse Contact | Ranking URL, missing disclosure, redirect trace |
| Mobile / desktop app store listing | Apple App Store / Google Play Store | Store Listing Report Flow (`reportaproblem.apple.com` / Play Console) | App ID, listing screenshot, misleading claim |

# Brittanto — Threat Model

> Update this document before launch. Personalize every row. Add adversaries specific to your situation.

---

## 1. What We Are Protecting

| Asset | Why It Matters |
|---|---|
| **Source identity** | Most critical. A named source faces arrest, job loss, or harm under Bangladesh's Cyber Protection Act 2026. |
| **Submission contents** | Before verification. Unverified or early-leaked content can tip off subjects, harm innocents, or compromise investigations. |
| **Editorial team identity** | Operators can be targeted legally or physically. |
| **Decryption keys** | If these are seized, all past encrypted submissions may be readable. |
| **Platform integrity** | Published documents must not be tampered with. Forgery claims destroy credibility. |
| **Platform availability** | If the site is taken down, sources have no channel and the archive is lost. |

---

## 2. Adversaries

| Adversary | Capabilities | Goal |
|---|---|---|
| **Bangladesh state agencies** (CTTC, DB, NSI) | Network surveillance (BTRC-level), legal orders to hosting providers, device seizure, international Mutual Legal Assistance Treaty (MLAT) requests | Identify and arrest sources and operators; shut down platform |
| **Powerful subjects of investigation** | Money, lawyers, private investigators, political connections, ability to pressure hosting providers and domain registrars | Identify leaker; defamation suits; takedown orders |
| **Opportunistic hackers** | Phishing, exploit kits, brute force | Access submissions or editorial files; deface publication site |
| **Targeted state-linked hackers** | APT-level attacks, spear phishing, watering hole attacks | Access encrypted submissions; track source or editor devices |
| **Infiltrators** | Pose as sources or volunteer editors | Extract source details; introduce compromised submissions |
| **Platform operator (yourself)** | Full access to everything | Human error — the most common failure mode |

---

## 3. Mitigations by Threat

| Threat | Mitigation | Status |
|---|---|---|
| Network surveillance of sources | Tor onion service; source guide warns against clearnet use | Phase 1 |
| Server seizure | Client-side encryption (GlobaLeaks); keys never on server; encrypted disk | Phase 1 |
| Server hack | Hardened Ubuntu; SSH keys only; fail2ban; minimal attack surface | Phase 1 |
| File metadata identifying source | MAT2 + exiftool strip; PDF flattening; manual review for unique content | Phase 2–3 |
| Device seizure of editor | Tails OS (no persistent trace); decryption key on hardware token (YubiKey) | Phase 1 |
| Identification via unique content phrases | Manual editorial review; awareness of small distribution lists | Ongoing |
| DDoS / platform takedown | Static Cloudflare Pages site; multiple mirrors in different jurisdictions | Phase 3 |
| Forgery claims against published docs | SHA-256 hashes + PGP-signed manifests published alongside documents | Phase 2 |
| Legal pressure on hosting provider | Oracle Cloud Frankfurt jurisdiction (Germany, EU); Cloudflare US for public site | Phase 1 |
| Insider / infiltration | Need-to-know access only; separate duties; no shared keys | Operational |
| Operator error | Checklists, Tails OS, written SOPs, test runs with fake data | Ongoing |

---

## 4. Out of Scope (Limitations)

- **Content-based identification**: No tool prevents identification if the document itself names or uniquely describes the source (e.g. the only person in a room, internal reference numbers). This requires editorial judgment.
- **Coerced disclosure**: If an operator is physically coerced, technical measures have limits. This requires legal protections and organizational support.
- **Source device compromise**: If the source's device is already compromised before submission, Tor and GlobaLeaks cannot help. The source safety guide addresses this.
- **Solo operator risk**: A solo operator is a single point of failure for all duties. Find at least one trusted co-editor before launch.

---

## 5. Assumptions

- Tor is not broken for typical adversaries in this context.
- GlobaLeaks, MAT2, and GPG are correctly implemented and uncompromised in their upstream releases.
- The editor's physical device is not already compromised when using Tails.
- Oracle Cloud's German data center is outside Bangladesh's direct legal reach for routine takedowns.

---

*Last reviewed: [DATE] by [OPERATOR PSEUDONYM]*


# Brittanto — Standard Operating Procedure: Intake & Review

*Follow this procedure for every submission. No exceptions.*

---

## Before You Begin

- [ ] You are on a **Tails OS** session booted from USB.
- [ ] Your decryption YubiKey is inserted.
- [ ] You are connected through **Tor only** (Tails enforces this by default).
- [ ] The room is private. No cameras. No observers.
- [ ] You have at least **2 uninterrupted hours** for this session.

---

## Step 1: Access GlobaLeaks Admin Panel

1. Open Tor Browser (included in Tails).
2. Navigate to: `http://[ONION_ADDRESS].onion/admin`
3. Log in with admin credentials (from your offline KeePassXC database).
4. Do **not** bookmark this address. Navigate manually each time.

---

## Step 2: Review Submissions

For each pending submission:

1. Note the submission date/time and any text the source included.
2. Download all attached files. Files are stored encrypted on the server.
3. Decrypt files using your YubiKey (GlobaLeaks will prompt for the key).
4. Save decrypted files **only to RAM** (Tails does not write to disk by default).

> ⚠️ Do not transfer decrypted files to any networked device. Do not email them to yourself. Do not upload to any cloud service.

---

## Step 3: First Pass — Plausibility

Before detailed review, do a quick sanity check:

| Question | Action if No |
|---|---|
| Does the file actually open and display content? | Note in case file; ask source for clarification via GlobaLeaks reply |
| Is the content clearly relevant to our editorial scope (Bangladesh public interest)? | Mark as out of scope; close case |
| Is this obviously fabricated (inconsistent fonts, impossible dates, implausible content)? | Mark as rejected; document reasoning |
| Does reviewing this require specialized knowledge I don't have? | Pause; consult expert (without sharing the actual document) |

---

## Step 4: Sanitization (Preliminary)

Before doing detailed editorial work, send the file through the sanitization pipeline:

1. Copy the decrypted file to the **isolated sanitization VM** (no network connection).
2. Run: `python pipeline/sanitize.py --input ./raw/ --output ./clean/`
3. Review the exiftool report. Confirm all dangerous metadata fields are stripped.
4. Run: `python pipeline/ocr.py --input ./clean/ --output ./ocr/` (for PDFs)
5. Confirm the OCR PDF is flat (no hidden layers, comments, tracked changes).

> Do not do editorial work on the raw decrypted file. Only work on the sanitized copy.

---

## Step 5: Verification Checklist

Work through this checklist systematically. Record your answers in an encrypted note.

### A. Document Authenticity

- [ ] **Internally consistent**: Are dates, names, amounts, and formats consistent throughout?
- [ ] **Format plausible**: Does the document look like a genuine example of its type (letterhead, file format, official numbering)?
- [ ] **Language appropriate**: Is the language, terminology, and register consistent with the purported source?
- [ ] **No impossible metadata**: Does any remaining technical metadata contradict the claimed provenance?

### B. Independent Corroboration

- [ ] **Second source**: Is there at least one independent source (second document, public record, or separate person) that corroborates the core claim?
- [ ] **Public records check**: Does the document align with publicly available government records, company filings, or news reports where applicable?
- [ ] **Previous reporting**: Has anyone else reported on this? Does the document add new information?

### C. Harm Assessment

- [ ] **Private individuals identified**: Have all private individuals (non-public figures) been identified and their details redacted?
- [ ] **Source identifying information**: Could any detail in the document or its context identify the source? (Small distribution lists, unique phrasing, the only person who had access?)
- [ ] **Physical safety risk**: Could publishing this endanger anyone's physical safety? If yes, do not publish without additional safeguards and legal advice.
- [ ] **Printer tracking dots**: For scanned documents — have you checked for yellow tracking dots? (Use blue light or dedicated tools.)

### D. Legal & Editorial

- [ ] **Subject right of reply**: Has the subject been notified and given at least 72 hours to respond? (Exception: imminent ongoing public harm.)
- [ ] **Legal review done**: Has a lawyer reviewed the publication plan?
- [ ] **Public interest statement**: Write one paragraph explaining why publishing this serves the Bangladeshi public.

---

## Step 6: Editorial Decision

**Approve**: All checklist items complete. Proceed to full sanitization and publication pipeline.

**Hold**: Checklist incomplete. Document what is needed. Reply to source via GlobaLeaks if applicable.

**Reject**: Document is not genuine, out of scope, or harm outweighs benefit. Record reason. Do not keep copies.

---

## Step 7: Reply to Source (if applicable)

If you need more information or want to acknowledge receipt:
1. Use the GlobaLeaks reply function only.
2. Do not ask for personally identifying information.
3. Do not communicate outside GlobaLeaks.

---

## Step 8: End of Session

1. Close all browser tabs.
2. Remove YubiKey and store it securely.
3. Shut down Tails (RAM is wiped on shutdown).
4. Lock your physical location.

---

*Completed checklist records should be stored in an encrypted file (e.g., Cryptomator vault or VeraCrypt container) on an offline or air-gapped device only.*


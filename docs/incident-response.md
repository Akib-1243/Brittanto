# Brittanto — Incident Response Plan

*Read this before an incident happens. Practice these steps with fake/test scenarios.*

---

## General Principles

1. **Stop before you act.** Panicked responses cause more damage. Take 10 minutes to think.
2. **Document everything.** Write down what happened, when, what you did, and what you found — in an encrypted note, not online.
3. **Assume the worst.** If a system might be compromised, treat it as fully compromised until proven otherwise.
4. **Source safety first.** Every decision must put source safety above platform continuity.

---

## Scenario 1: Intake Server Seized or Taken Offline

**Signs:** You cannot reach the `.onion` address. Hosting provider sends you a notice. You receive a legal demand.

**Immediate actions (first 30 minutes):**
1. Do NOT log in to the server or attempt to access it.
2. Do NOT contact the hosting provider from a non-anonymous channel.
3. Confirm the server is actually down (check from Tor, from a different network, from a trusted peer).
4. If seized: assume all encrypted submissions on the server may be accessible to whoever seized it. GlobaLeaks stores only ciphertext — the content is safe as long as the decryption key was never on the server. Confirm this.
5. If the server is simply unreachable (DDoS, outage): wait and monitor. Do not take action until you understand the cause.

**Within 24 hours:**
- [ ] Notify your journalist/NGO partner (via Signal or encrypted channel) that intake is offline.
- [ ] Update the publication site with a notice: intake is temporarily unavailable.
- [ ] Contact a digital-rights organization or legal counsel.
- [ ] Do NOT publicly name the hosting provider or describe the seizure until you have legal advice.

**Recovery:**
- Provision a new intake server (Oracle Cloud or 1984 Hosting) using the Ansible playbooks.
- Install GlobaLeaks fresh. The old server's data is not recoverable — this is by design.
- Generate new platform keys.
- Update the `.onion` address on the publication site.
- Publish a statement about the incident (after legal advice).

---

## Scenario 2: Decryption Key Compromised

**Signs:** Someone contacts you claiming to have your private key. You notice unauthorized access to a Tails session. Your YubiKey is lost or stolen.

**Immediate actions:**
1. **Revoke the compromised key immediately**: publish a key revocation certificate to public keyservers.
2. Contact GlobaLeaks admin and change the platform encryption key.
3. Any submissions received while the old key was active should be treated as potentially readable by the adversary.
4. Do NOT attempt to identify compromised sources — this creates a record.

**Recovery:**
- Generate a new PGP keypair on an air-gapped device.
- Load new private key onto a new YubiKey.
- Update the public key on the GlobaLeaks platform.
- Publish a notice on the publication site about the key rotation.
- If sources are at risk: consult legal counsel and digital-rights organizations immediately. You cannot contact sources directly — they must come to you.

---

## Scenario 3: Operator Device Seized

**Signs:** Your personal device is taken by law enforcement. You are detained.

**Preparation (do this now, before it happens):**
- Editorial work is done only on Tails OS — no persistent data on physical devices.
- YubiKey (not your laptop) holds the keys.
- Your normal laptop contains nothing related to Brittanto.
- Your GlobaLeaks credentials are in an offline KeePassXC database on an encrypted USB — not on a device that travels with you normally.

**If your device is seized:**
- Tails leaves no trace on the host laptop. There is nothing to find on the device.
- The YubiKey requires a PIN. Do not disclose the PIN.
- Seek legal representation immediately.
- The platform can continue operating if the YubiKey PIN is not disclosed, because there is no persistent data on the laptop.

**If the YubiKey is seized AND you are compelled to give the PIN:**
- This is the worst case. Consult a lawyer about your rights and obligations under Bangladesh law.
- Revoke the key immediately if you are able to (see Scenario 2).

---

## Scenario 4: A Source Is Identified or at Risk

**Signs:** A source contacts you saying they have been approached by law enforcement. A story appears in news media identifying someone as a source for Brittanto.

**Immediate actions:**
1. Do NOT contact the source through any channel other than the GlobaLeaks receipt code system — and even then, consider carefully whether contact helps or hinders their safety.
2. Do NOT publish anything that might confirm or deny the identification.
3. Contact your digital-rights organization partner and lawyer immediately.
4. Review whether the source could have been identified through: (a) file metadata we missed, (b) the content of the document, (c) the source's own behavior, or (d) a leak from within our editorial process.

**After the immediate crisis:**
- Conduct a full review of the sanitization pipeline to find any gaps.
- Update your SOPs.
- If the identification came from our failure, publish a transparent account (after legal advice) of what happened and what was fixed.

---

## Scenario 5: Publication Site Defaced or Taken Down

**Signs:** The Cloudflare Pages site shows content you did not publish. The domain stops resolving. Cloudflare suspends the account.

**Immediate actions:**
1. If defaced: take a screenshot for records. Roll back via GitHub — revert the commit and push to trigger a Cloudflare Pages rebuild.
2. If domain seized: the content is still on GitHub and Cloudflare Pages. Set up a mirror immediately at a different domain.
3. If Cloudflare suspends the account: deploy to GitHub Pages, Render, or Netlify as a temporary mirror.

**Preventive measures already in place:**
- All published content is in the GitHub repository — no content exists only on Cloudflare.
- Any mirror can serve the same static files.
- The signed hash manifest proves the integrity of the content regardless of which mirror serves it.

---

## Contacts and Resources (Fill In Before Launch)

| Resource | Contact | Secure Channel |
|---|---|---|
| Legal counsel (Bangladesh) | [NAME] | Signal: [NUMBER] |
| Digital-rights partner | [ORGANIZATION] | [CONTACT] |
| Access Now Digital Security Helpline | +1-888-xxxxxxx | [accessnow.org/help](https://www.accessnow.org/help/) |
| Journalist partner | [NAME] | Signal: [NUMBER] |
| Backup operator | [NAME] | Signal: [NUMBER] |

---

## Practice Drill Checklist (Do This Before Launch)

- [ ] Redeploy the intake server from scratch using Ansible playbooks (on a test VM).
- [ ] Rotate the platform decryption key and confirm GlobaLeaks accepts the new key.
- [ ] Restore from an encrypted backup to a fresh VM.
- [ ] Roll back the publication site to a previous commit via GitHub.
- [ ] Deploy the site to a secondary mirror (GitHub Pages or Render).
- [ ] Verify the signed hash manifest from a clean machine with no prior keys imported.


# Brittanto — Intake Infrastructure (`infra/`)

Configuration and playbooks for the **Intake Server** (GlobaLeaks + Tor Onion Service).

## Files

- [playbooks/harden.yml](playbooks/harden.yml) — Hardens Ubuntu (SSH key-only auth, UFW firewall, fail2ban, automatic security updates, kernel sysctl, suppresses client IP logging).
- [playbooks/install-globaleaks.yml](playbooks/install-globaleaks.yml) — Verifies the official GlobaLeaks installer SHA-256 checksum and installs GlobaLeaks (which also provisions its own v3 Tor onion service).
- [playbooks/tor-onion.yml](playbooks/tor-onion.yml) — Optional standalone Tor hidden service setup (skip when using `install-globaleaks.yml` to avoid duplicate Tor configs).
- [inventory.ini](inventory.ini) — Ansible host inventory (`YOUR_ORACLE_CLOUD_IP` placeholder).
- [firewall-rules.sh](firewall-rules.sh) — Standalone UFW firewall reference script.

---

## Option A: Local Demo VM (Windows Multipass)

For local testing without cloud hosting or a credit card:

```powershell
winget install Canonical.Multipass
multipass launch 22.04 --name brittanto-intake --memory 2G --disk 15G
multipass shell brittanto-intake
```

Inside the VM:
```bash
curl -sL https://deb.globaleaks.org/install-globaleaks.sh -o /tmp/install-globaleaks.sh
sudo bash /tmp/install-globaleaks.sh
```

> **Note after rebooting the VM:** Multipass VMs can drift in system time across sleeps, which prevents Tor from publishing `.onion` descriptors. Inside the VM run:
> ```bash
> sudo timedatectl set-ntp true
> sudo systemctl restart systemd-timesyncd tor globaleaks
> ```

---

## Option B: Remote Privacy-Friendly Ubuntu VPS (Ansible)

1. Copy `infra/` into your Linux/WSL home folder (`cp -r /mnt/c/.../infra ~/brittanto-infra` — Ansible ignores `ansible.cfg` in world-writable `/mnt/c/` directories).
2. Update `inventory.ini` with your server's IP and SSH key (`~/.ssh/id_ed25519`).
3. Set `globaleaks_installer_sha256` in `playbooks/install-globaleaks.yml` using the current SHA-256 checksum from `docs.globaleaks.org`.
4. Run:
   ```bash
   ansible intake -i inventory.ini -m ping
   ansible-playbook -i inventory.ini playbooks/harden.yml
   ansible-playbook -i inventory.ini playbooks/install-globaleaks.yml
   ```
5. For real production operations, restrict admin SSH to a Tor onion service or VPN so your home IP is never logged by the VPS provider.

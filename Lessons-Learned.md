# Lessons Learned — Lab 1

## Technical challenges encountered

### 1. VirtualBox network type confusion (Internal Network vs Host-only)
Initial setup used "Internal Network" (intnet), which has no built-in DHCP
server, causing indefinite boot hangs on `systemd-networkd-wait-online`.
**Fix**: switched to VirtualBox's built-in Host-only Network, which ships
with a working DHCP server by default — no manual `VBoxManage` DHCP setup
required.

### 2. kdump-tools blocking boot on low-RAM VM
The installer's live environment hung on `kdump-tools.service` during boot,
consistent with known issues on VMs with limited RAM. **Fix**: temporarily
increased RAM to 2GB during installation, reduced back to 1GB post-install.

### 3. Host-only network has no internet access by design
After switching to Host-only for lab isolation, `apt update` failed with
DNS resolution errors. **Fix**: added a second NAT-attached network adapter
for internet access, keeping the lab traffic isolated on the Host-only
adapter — a good real-world analogy for network segmentation.

### 4. Netplan YAML syntax error
Attempted static IP config using `dhcp4: [IP/mask]`, which is invalid —
`dhcp4` expects a boolean, static addresses belong under a separate
`addresses` key. Corrected YAML:
```yaml
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: false
      addresses: [192.168.56.107/24]
    enp0s8:
      dhcp4: true
```

### 5. SSH connection refused when transferring files from Kali
`scp` from Windows host to Kali failed with "Connection refused" — Kali
ships with `openssh-server` installed but disabled by default. **Fix**:
`sudo systemctl enable ssh --now`.

## Key takeaways
- Network architecture decisions in VirtualBox (Internal vs Host-only vs NAT)
  have real operational consequences — same lesson applies to production
  network segmentation.
- Low-RAM environments surface real troubleshooting scenarios (kdump-tools)
  that wouldn't appear on well-resourced systems — valuable hands-on debugging
  practice.
- Documentation discipline (naming conventions for pcap/screenshots) made
  writing this README significantly faster.

## What I'd do differently next time
- Pre-configure the dual network adapter (Host-only + NAT) from the start
  to avoid the mid-lab reconfiguration.
- Disable kdump-tools proactively on lab VMs before installation.
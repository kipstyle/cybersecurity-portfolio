# Lab 1 — Network Traffic Analysis with Wireshark

## 🎯 Objective

Hands-on lab demonstrating packet-level network analysis skills relevant to
SOC Analyst / Blue Team roles: traffic capture, filtering, and identification
of network reconnaissance patterns and credential exposure risks.

## 🏗️ Architecture

![Network Diagram](architecture/network-diagram.png)

| VM | Role | OS | IP (Host-only) | RAM | vCPU |
|---|---|---|---|---|---|
| Kali Linux | Attacker / Analyst | Kali Rolling | 192.168.56.108 | 2 GB | 1 |
| Ubuntu Server | Target | Ubuntu 26.04 LTS | 192.168.56.107 | 1 GB | 1 |

**Network setup**: VirtualBox Host-only network (`VirtualBox Host-Only
Ethernet Adapter`, 192.168.56.0/24) for isolated lab traffic between the two
VMs. Each VM also has a separate NAT adapter for internet access (updates
and package installation only) — the lab traffic itself stays fully isolated
on the Host-only network.

## 🔬 Lab Manipulations

### 1. ARP/ICMP baseline capture
Captured ARP resolution and ICMP echo request/reply between Kali and Ubuntu
Server. Analyzed packet encapsulation layer by layer (Ethernet → IP → ICMP).

📦 `captures/01-arp-icmp-capture.pcapng`
📸 `screenshots/screenshot-01-arp-request-reply.png`
📸 `screenshots/screenshot-02-icmp-echo-request-reply.png`
📸 `screenshots/screenshot-03-icmp-packet-detail-layers.png`

### 2. Nmap SYN scan detection
Performed a full port SYN scan (`nmap -sS -p-`) against the target and
identified the characteristic pattern in Wireshark: a burst of SYN packets
to sequential ports with minimal SYN-ACK responses.

📦 `captures/02-nmap-syn-scan.pcapng`
📸 `screenshots/screenshot-04-nmap-syn-scan-filtered.png`
📸 `screenshots/screenshot-05-nmap-conversations-stats.png`

### 3. Plaintext credential exposure (FTP)
Installed `vsftpd` on the target and connected via `ftp` from Kali.
Demonstrated how FTP transmits credentials unencrypted — directly readable
in Wireshark (`USER` / `PASS` commands). Illustrates the real-world risk of
legacy protocols and the rationale for SFTP/SSH.

📦 `captures/03-ftp-plaintext.pcapng`
📸 `screenshots/screenshot-06-ftp-plaintext-credentials.png`
⚠️ Credentials redacted/blurred in the published screenshot.

### 4. DNS query analysis
Captured and analyzed DNS query/response pairs (`dig example.com`),
examining query type, answer records, and TTL values.

📦 `captures/04-dns-query.pcapng`
📸 `screenshots/screenshot-07-dns-query-response.png`
📸 `screenshots/screenshot-08-dns-packet-detail.png`

## 🛠️ Skills Demonstrated

- Packet-level analysis (OSI/TCP-IP model, protocol encapsulation)
- Wireshark display & capture filters
- Network reconnaissance pattern recognition (port scan signatures)
- Risk assessment of unencrypted protocols
- VirtualBox network architecture design (Host-only + NAT segmentation)
- Linux system administration (Netplan static IP, SSH, service management)
- Evidence documentation for incident response workflows

## 📂 Repository Structure

lab-01-wireshark-network-analysis/
├── README.md
├── architecture/
│ └── network-diagram.png
├── screenshots/
│ ├── screenshot-01-arp-request-reply.png
│ ├── screenshot-02-icmp-echo-request-reply.png
│ ├── screenshot-03-icmp-packet-detail-layers.png
│ ├── screenshot-04-nmap-syn-scan-filtered.png
│ ├── screenshot-05-nmap-conversations-stats.png
│ ├── screenshot-06-ftp-plaintext-credentials.png
│ ├── screenshot-07-dns-query-response.png
│ └── screenshot-08-dns-packet-detail.png
├── captures/
│ ├── 01-arp-icmp-capture.pcapng
│ ├── 02-nmap-syn-scan.pcapng
│ ├── 03-ftp-plaintext.pcapng
│ └── 04-dns-query.pcapng
├── filters-cheatsheet.md
└── lessons-learned.md


## 🔁 How to Reproduce

1. Create two VMs in VirtualBox: Kali Linux (2 GB RAM) and Ubuntu Server
   26.04 LTS (1 GB RAM).
2. Attach both VMs to the same **Host-only Network**
   (`VirtualBox Host-Only Ethernet Adapter`) — DHCP is enabled by default
   on this network type.
3. Add a second **NAT** adapter to each VM for internet access during setup
   (package installation, updates).
4. On Ubuntu Server: install and enable `openssh-server` and `vsftpd`;
   optionally set a static IP via Netplan for reproducibility.
5. On Kali: verify `wireshark` and `nmap` are present (installed by default).
6. Follow the 4 manipulations described above, applying the corresponding
   filters (see `filters-cheatsheet.md`).

## 📚 Lessons Learned

See [lessons-learned.md](lessons-learned.md) for the full breakdown of
troubleshooting encountered (VirtualBox network type selection, boot hang
on `kdump-tools`, Host-only/NAT segmentation, Netplan syntax, SSH service
activation on Kali).

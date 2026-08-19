# Lab 1 — Network Traffic Analysis with Wireshark

## 🎯 Objective
Hands-on lab demonstrating packet-level network analysis skills relevant to
SOC Analyst / Blue Team roles: traffic capture, filtering, and identification
of network reconnaissance and credential exposure patterns.

## 🏗️ Architecture
![Network Diagram](architecture/network-diagram.png)

| VM | Role | OS | IP (Host-only) | RAM |
|---|---|---|---|---|
| Kali Linux | Attacker/Analyst | Kali Rolling | 192.168.56.108 | 1.5-2 GB |
| Ubuntu Server | Target | Ubuntu 26.04 LTS | 192.168.56.107 | 1 GB |

**Network setup**: VirtualBox Host-only network for isolated lab traffic,
NAT adapter on each VM for internet access (updates only).

## 🔬 Lab Manipulations

### 1. ARP/ICMP baseline capture
Captured ARP resolution and ICMP echo request/reply between Kali and Ubuntu
Server. Analyzed packet encapsulation layer by layer (Ethernet → IP → ICMP).
📸 See `screenshots/screenshot-01` to `03`
📦 `captures/01-arp-icmp-capture.pcapng`

### 2. Nmap SYN scan detection
Performed a full port SYN scan (`nmap -sS -p-`) against the target and
identified the characteristic pattern in Wireshark: high volume of SYN
packets to sequential ports with minimal SYN-ACK responses.
📸 See `screenshots/screenshot-04` and `05`
📦 `captures/02-nmap-syn-scan.pcapng`

### 3. Plaintext credential exposure (FTP)
Demonstrated how FTP transmits credentials unencrypted, directly readable
in Wireshark. Compared with SFTP (SSH-based) showing encrypted, unreadable
traffic — illustrating the real-world risk of legacy protocols.
📸 See `screenshots/screenshot-06`
📦 `captures/03-ftp-plaintext.pcapng`
⚠️ Credentials redacted in public screenshots.

### 4. DNS query analysis
Captured and analyzed DNS query/response pairs, examining query type,
answer records, and TTL values.
📸 See `screenshots/screenshot-07` and `08`
📦 `captures/04-dns-query.pcapng`

## 🛠️ Skills Demonstrated
- Packet-level analysis (OSI/TCP-IP model, protocol encapsulation)
- Wireshark display & capture filters
- Network reconnaissance pattern recognition
- Risk assessment of unencrypted protocols
- VirtualBox network architecture (Host-only + NAT segmentation)
- Evidence documentation for incident response workflows

## 🔁 How to Reproduce
1. Set up two VMs (Kali + Ubuntu Server) on a VirtualBox Host-only network
2. Add a NAT adapter to each VM for internet access
3. Install Wireshark, vsftpd (target), nmap (attacker)
4. Follow the 4 manipulations above, applying the corresponding filters

## 📚 Lessons Learned
See [lessons-learned.md](lessons-learned.md)

## 🚀 Next Steps
- Analyze traffic from public malware PCAP samples (Malware-Traffic-Analysis.net)
- Automate detection of scan patterns with Zeek (see Lab 6/7)# cybersecurity-portfolio
Progressive cybersecurity labs — Network Analysis, Linux Hardening, Active Directory, SOC operations

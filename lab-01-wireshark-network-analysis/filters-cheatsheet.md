# Wireshark Filters Cheat-Sheet

| Filter | Purpose |
|---|---|
| `arp` | Show ARP requests/replies |
| `icmp` | Show ping traffic |
| `tcp.flags.syn == 1 && tcp.flags.ack == 0` | Isolate SYN packets (scan detection) |
| `ftp` | Show FTP control traffic (plaintext creds) |
| `dns` | Show DNS queries/responses |
| `ssh` | Show SSH traffic (encrypted, for comparison) |
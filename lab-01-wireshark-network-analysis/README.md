# Lab 1 — Analyse du trafic réseau avec Wireshark

## 🎯 Objectif

Lab pratique démontrant des compétences d'analyse réseau au niveau des paquets, pertinentes pour des postes d'analyste SOC / Blue Team : capture du trafic, filtrage, et identification de schémas de reconnaissance réseau et de risques d'exposition d'identifiants.

---

## 🏗️ Architecture

![Schéma réseau](architecture/network-diagram.png)

| VM | Rôle | OS | IP (Host-only) | RAM | vCPU |
|---|---|---|---|---|---|
| Kali Linux | Attaquant / Analyste | Kali Rolling | 192.168.56.108 | 2 Go | 1 |
| Ubuntu Server | Cible | Ubuntu 26.04 LTS | 192.168.56.107 | 1 Go | 1 |

**Configuration réseau** : réseau Host-only VirtualBox (`VirtualBox Host-Only Ethernet Adapter`, 192.168.56.0/24) pour isoler le trafic du lab entre les deux VM. Chaque VM dispose également d'une carte NAT distincte pour l'accès à Internet (mises à jour et installation de paquets uniquement) — le trafic du lab lui-même reste entièrement isolé sur le réseau Host-only.

---

## 🔬 Manipulations du lab

### 1. Capture de référence ARP/ICMP

Capture de la résolution ARP et des échanges ICMP echo request/reply entre Kali et Ubuntu Server. Analyse de l'encapsulation des paquets couche par couche (Ethernet → IP → ICMP).

- 📦 `captures/01-arp-icmp-capture.pcapng`
- 📸 `screenshots/screenshot-01-arp-request-reply.png`
- 📸 `screenshots/screenshot-02-icmp-echo-request-reply.png`
- 📸 `screenshots/screenshot-03-icmp-packet-detail-layers.png`

### 2. Détection d'un scan SYN Nmap

Réalisation d'un scan SYN complet de tous les ports (`nmap -sS -p-`) contre la cible, et identification dans Wireshark du schéma caractéristique : une rafale de paquets SYN vers des ports séquentiels avec très peu de réponses SYN-ACK.

- 📦 `captures/02-nmap-syn-scan.pcapng`
- 📸 `screenshots/screenshot-04-nmap-syn-scan-filtered.png`
- 📸 `screenshots/screenshot-05-nmap-conversations-stats.png`

### 3. Exposition d'identifiants en clair (FTP)

Installation de `vsftpd` sur la cible et connexion via `ftp` depuis Kali. Démonstration de la transmission des identifiants non chiffrés par FTP — directement lisibles dans Wireshark (commandes `USER` / `PASS`). Illustre le risque réel des protocoles historiques et la raison d'être de SFTP/SSH.

- 📦 `captures/03-ftp-plaintext.pcapng`
- 📸 `screenshots/screenshot-06-ftp-plaintext-credentials.png`

> ⚠️ Identifiants masqués/floutés dans la capture d'écran publiée.

### 4. Analyse des requêtes DNS

Capture et analyse de paires requête/réponse DNS (`dig example.com`), avec examen du type de requête, des enregistrements de réponse et des valeurs de TTL.

- 📦 `captures/04-dns-query.pcapng`
- 📸 `screenshots/screenshot-07-dns-query-response.png`
- 📸 `screenshots/screenshot-08-dns-packet-detail.png`

---

## 🛠️ Compétences démontrées

- Analyse au niveau des paquets (modèle OSI/TCP-IP, encapsulation des protocoles)
- Filtres d'affichage et de capture Wireshark
- Reconnaissance de schémas de reconnaissance réseau (signatures de scan de ports)
- Évaluation des risques des protocoles non chiffrés
- Conception d'architecture réseau VirtualBox (segmentation Host-only + NAT)
- Administration système Linux (IP statique Netplan, SSH, gestion des services)
- Documentation des preuves pour les processus de réponse à incident

---

## 📂 Structure du dépôt

```text
lab-01-wireshark-network-analysis/
├── README.md
├── architecture/
│   └── network-diagram.png
├── screenshots/
│   ├── screenshot-01-arp-request-reply.png
│   ├── screenshot-02-icmp-echo-request-reply.png
│   ├── screenshot-03-icmp-packet-detail-layers.png
│   ├── screenshot-04-nmap-syn-scan-filtered.png
│   ├── screenshot-05-nmap-conversations-stats.png
│   ├── screenshot-06-ftp-plaintext-credentials.png
│   ├── screenshot-07-dns-query-response.png
│   └── screenshot-08-dns-packet-detail.png
├── captures/
│   ├── 01-arp-icmp-capture.pcapng
│   ├── 02-nmap-syn-scan.pcapng
│   ├── 03-ftp-plaintext.pcapng
│   └── 04-dns-query.pcapng
├── filters-cheatsheet.md
└── lessons-learned.md
```

---

## 🔁 Comment reproduire

1. Créer deux VM dans VirtualBox : Kali Linux (2 Go de RAM) et Ubuntu Server 26.04 LTS (1 Go de RAM).
2. Attacher les deux VM au même **réseau Host-only** (`VirtualBox Host-Only Ethernet Adapter`) — le DHCP est activé par défaut sur ce type de réseau.
3. Ajouter une seconde carte **NAT** à chaque VM pour l'accès à Internet pendant l'installation (installation de paquets, mises à jour).
4. Sur Ubuntu Server : installer et activer `openssh-server` et `vsftpd` ; configurer éventuellement une IP statique via Netplan pour la reproductibilité.
5. Sur Kali : vérifier que `wireshark` et `nmap` sont présents (installés par défaut).
6. Suivre les 4 manipulations décrites ci-dessus en appliquant les filtres correspondants (voir [`filters-cheatsheet.md`](filters-cheatsheet.md)).

---

## 📚 Leçons apprises

Voir [lessons-learned.md](lessons-learned.md) pour le détail complet des problèmes rencontrés (choix du type de réseau VirtualBox, blocage au démarrage sur `kdump-tools`, segmentation Host-only/NAT, syntaxe Netplan, activation du service SSH sur Kali).

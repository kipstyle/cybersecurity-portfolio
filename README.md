# 🛡️ Cybersecurity Portfolio

Labs progressifs en cybersécurité : analyse réseau, gestion des identités et des accès, architecture réseau sécurisée, avec une orientation **SOC / Blue Team** et **infrastructure sécurisée**.

Chaque lab est documenté avec son objectif, son environnement, sa démarche, ses preuves (captures, fichiers, schémas) et, quand c'est pertinent, les difficultés rencontrées.

---

## 📚 Labs

| # | Lab | Thèmes | Outils / technologies |
|---|-----|--------|-----------------------|
| 01 | [Analyse du trafic réseau avec Wireshark](./lab-01-wireshark-network-analysis) | Analyse de paquets, détection de scan de ports, exposition d'identifiants en clair, DNS | Wireshark, Nmap, VirtualBox, Kali Linux, Ubuntu Server |
| 02 | [RBAC avec Keycloak](./lab-02-RBAC-Keycloak) | Contrôle d'accès par rôles, gestion des identités, audit des accès | Keycloak, Python |
| 03 | [Architecture réseau sécurisée d'un NOC](./lab-03-architecture-reseau-securisee) | Défense en profondeur, haute disponibilité, segmentation VLAN, durcissement L2/L3, NGFW, DMZ, Data Center virtualisé | Collapsed Core (SVL/vPC), NGFW HA, MLAG, 802.1X, OSPF/HSRP, ESXi, SNMPv3, Syslog/SIEM |

---

## 🔎 Aperçu de chaque lab

### Lab 01 — Analyse du trafic réseau avec Wireshark
Capture et analyse de trafic entre deux machines virtuelles isolées : résolution ARP et ICMP, détection d'un scan SYN Nmap, lecture d'identifiants FTP en clair, analyse de requêtes DNS. Illustre les risques des protocoles non chiffrés et les schémas de reconnaissance réseau.
📎 [Lessons learned](./lab-01-wireshark-network-analysis/lessons-learned.md) · [Filtres Wireshark](./lab-01-wireshark-network-analysis/filters-cheatsheet.md)

### Lab 02 — RBAC avec Keycloak
Mise en place d'un contrôle d'accès par rôles (RBAC) avec Keycloak : configuration du realm, définition des rôles, groupes et utilisateurs, attribution des accès et audit, automatisés par scripts Python.

### Lab 03 — Architecture réseau sécurisée d'un NOC
Conception et documentation d'une architecture réseau d'entreprise sécurisée, en 5 vues : double accès Internet, cluster de pare-feux NGFW en haute disponibilité, Collapsed Core, couche d'accès durcie, DMZ isolée et Data Center virtualisé. Le dossier détaille chaque mécanisme de sécurité (principe, menace couverte, mise en œuvre) et le lien avec les besoins d'un NOC (visibilité, administration sécurisée, résilience).

---

## 🛠️ Compétences couvertes

| Domaine | Compétences |
|---|---|
| **Analyse réseau & SOC** | Analyse de paquets, filtres Wireshark, détection de reconnaissance (scan de ports), évaluation des risques des protocoles non chiffrés |
| **Identités & accès** | RBAC, Keycloak, automatisation par scripts Python, audit des droits |
| **Architecture réseau** | Collapsed Core, MLAG, SVL / vPC, LACP, HSRP, OSPF, plan d'adressage VLAN, DMZ |
| **Sécurité réseau** | 802.1X, DHCP Snooping, DAI, IP Source Guard, CoPP, NGFW (IPS/IDS, filtrage Web/DNS, inspection TLS) |
| **Exploitation & supervision** | SNMPv3, Syslog / SIEM, bastion d'administration, TACACS+ / RADIUS |
| **Systèmes & virtualisation** | VirtualBox, VMware ESXi / vSphere, Linux (Netplan, SSH), segmentation réseau |
| **Documentation** | Schémas d'architecture multi-vues, README structurés, retours d'expérience |

---

## 🗂️ Structure du dépôt

```text
cybersecurity-portfolio/
├── README.md
├── lab-01-wireshark-network-analysis/
├── lab-02-RBAC-Keycloak/
└── lab-03-architecture-reseau-securisee/
```

Chaque dossier de lab contient son propre `README.md` avec le détail complet.

---

## 🚧 À venir

Hardening Linux, Active Directory, opérations SOC.

---

## 📬 Contact

GitHub : [@kipstyle](https://github.com/kipstyle)

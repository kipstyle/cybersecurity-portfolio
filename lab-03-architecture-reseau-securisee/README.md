# Lab 3 — Architecture réseau sécurisée d'un NOC : Collapsed Core, Data Center virtualisé & NGFW en HA

## 🎯 Contexte et objectif

Ce dossier documente l'architecture réseau sécurisée conçue dans le cadre d'un projet de **mise en place d'un NOC (Network Operations Center)**. La conception de l'architecture (topologie, segmentation, plan d'adressage, contrôles de sécurité) et sa documentation ont été réalisées individuellement.

L'architecture repose sur une approche de **défense en profondeur** : double accès Internet redondant, cluster de pare-feux NGFW en haute disponibilité, cœur de réseau *collapsed core*, Data Center virtualisé (ESXi), couche d'accès durcie et DMZ isolée. Elle fournit au NOC un réseau **résilient**, **supervisable** et **administrable de façon sécurisée**.

---

## 📄 Documents d'architecture

Le schéma d'architecture est fourni en 5 vues, consultables directement ci-dessous, et en un seul PDF regroupant l'ensemble.

| Vue | Contenu | Document |
|---|---|---|
| 1. Topologie globale & Data Center | Vue d'ensemble, couches, DMZ et légende des interconnexions | [Topologie Globale & Data Center](docs/Topologie%20Globale%20%26%20Data%20Center.png) |
| 2. Détail WAN-Transit & NGFW-DMZ | Arrivées opérateurs, switches de transit, cluster NGFW, DMZ, matrice des interfaces | [Détail WAN-Transit & NGFW-DMZ](docs/D%C3%A9tail%20WAN-Transit%20%26%20NGFW-DMZ.png) |
| 3. Détail Core-ESXi & Access | Collapsed Core, VM du cluster ESXi, Port-Channels de la couche d'accès | [Détail Core-ESXi & Access](docs/D%C3%A9tail%20Core-ESXi%20%26%20Access.png) |
| 4. Sécurité Defense-in-Depth & VLAN | Contrôles de sécurité par couche et plan VLAN complet | [Sécurité Defense-in-Depth & VLAN](docs/S%C3%A9curit%C3%A9%20Defense-in-Depth%20%26%20VLAN.png) |
| 5. Connectivité hybride M365 | Parcours des flux vers Microsoft 365 | [Connectivité Hybride M365](docs/Connectivit%C3%A9%20Hybride%20M365.png) |

📕 **Document complet (PDF, 5 pages)** : [Architecture_CollapsedCore_DataCenter_v3.drawio.pdf](Architecture_CollapsedCore_DataCenter_v3.drawio.pdf)

---

## 🏗️ Couches de l'architecture

> 🔎 Voir : [Topologie globale](docs/Topologie%20Globale%20%26%20Data%20Center.png) · [Détail WAN / NGFW / DMZ](docs/D%C3%A9tail%20WAN-Transit%20%26%20NGFW-DMZ.png) · [Détail Core / ESXi / Access](docs/D%C3%A9tail%20Core-ESXi%20%26%20Access.png)

| Couche | Équipements | Rôle & haute disponibilité |
|---|---|---|
| **1. WAN & Transit** | ISP 1, ISP 2, CPE-01/02, WAN-SW-01/02 | Double accès fibre 1G, switches de transit en cluster **MLAG** (peer-link 2×40G), isolation L2 des VLAN 101 (ISP 1) et 102 (ISP 2) |
| **2. Security Edge** | FW-01 (actif), FW-02 (passif) | Cluster NGFW **Active-Passive**, synchronisation d'état HA1 + heartbeat HA2 (10G), basculement Dual-ISP via **IP SLA** |
| **3. Collapsed Core** | CORE-01, CORE-02 | Cœur L3 + agrégation en **SVL / vPC** (peer-link 2×40G), passerelles **HSRP**, routage **OSPF** authentifié |
| **4. Access Layer** | SW-ACC-01 à 04 | Commutation L2, Port-Channels **LACP** (2×10G) en double rattachement vers CORE-01/02, accès 1G |
| **Data Center** | ESXi-01, ESXi-02 | Cluster vSphere (HA / DRS), vDS en LACP (2×25G par hôte) raccordé **directement** au Core, sans switch intermédiaire |
| **DMZ** | DMZ-SW-01/02, Reverse Proxy, Serveur Web | DMZ isolée (VLAN 100), switches en MLAG, raccordée uniquement aux pare-feux |

### Répartition des interfaces du cluster NGFW

| Port-Channel | Zone | Débit | Rattachement |
|---|---|---|---|
| Po10 | Outside | LACP | WAN-SW-01 / WAN-SW-02 |
| Po20 | Inside (L3) | LACP | CORE-01 / CORE-02 |
| Po30 | DMZ | 2×10G LACP | DMZ-SW-01 / DMZ-SW-02 |

---

## 🔢 Plan d'adressage VLAN

> 🔎 Voir : [Sécurité Defense-in-Depth & VLAN](docs/S%C3%A9curit%C3%A9%20Defense-in-Depth%20%26%20VLAN.png)

| VLAN | Nom | Réseau | Passerelle | Remarques |
|---|---|---|---|---|
| 10 | Users | 192.168.10.0/24 | HSRP .254 (CORE-01 actif) | Postes utilisateurs |
| 20 | Administration & Bastion | 192.168.20.0/24 | HSRP .254 (CORE-01 actif) | SSHv2 / HTTPS autorisé vers équipements réseau & ESXi |
| 30 | Voice | 192.168.30.0/24 | HSRP .254 (CORE-02 actif) | QoS DSCP EF |
| 40 | Printers | 192.168.40.0/24 | HSRP .254 (CORE-02 actif) | Imprimantes |
| 50 | Serveurs virtualisés | 192.168.50.0/24 | HSRP .254 (CORE-01 actif) | AD, DNS, DHCP, RADIUS/TACACS+, applications |
| 60 | Monitoring, Syslog & Backup | 192.168.60.0/24 | HSRP .254 (CORE-02 actif) | Zabbix, Syslog/SIEM, Veeam |
| 99 | Quarantine (NAC 802.1X) | 192.168.99.0/24 | CORE-01/02 | Accès limité à la remédiation |
| 100 | DMZ isolée | 172.16.100.0/24 | Cluster NGFW | Isolation stricte du LAN et du Data Center |
| 101 / 102 | Transit WAN (ISP 1 / ISP 2) | 198.51.100.0/29 & 203.0.113.0/29 | — | Portés par WAN-SW-01/02 entre CPE et NGFW (L2 uniquement) |
| 103 | Transit Firewall ↔ Core | 10.0.103.0/29 | — | Routage L3 OSPF Area 0 entre FW-01/02 et CORE-01/02 |

> Les plages 198.51.100.0/29 et 203.0.113.0/29 sont des plages de documentation (RFC 5737) : aucune adresse réelle n'est utilisée.

La répartition des rôles HSRP entre les deux Core (VLAN 10, 20, 50 sur CORE-01 ; VLAN 30, 40, 60 sur CORE-02) répartit la charge de routage tout en gardant chaque équipement en secours de l'autre.

---

## 🖥️ Services virtualisés (cluster ESXi)

> 🔎 Voir : [Détail Core-ESXi & Access](docs/D%C3%A9tail%20Core-ESXi%20%26%20Access.png)

| VM | Fonction | VLAN | Adresse |
|---|---|---|---|
| VM-DC-01 / VM-DC-02 | Active Directory (AD DS), DNS interne, DHCP | 50 | 192.168.50.10 – .12 |
| VM-AAA-01 | RADIUS (802.1X) & TACACS+ (administration des équipements) | 50 | 192.168.50.20 |
| VM-SYSLOG-01 | Collecteur Syslog centralisé & SIEM | 60 | 192.168.60.10 |
| VM-ZABBIX-01 | Supervision SNMPv3 & métriques | 60 | 192.168.60.20 |
| VM-BASTION-01 | Bastion d'administration (MFA / SSHv2 / HTTPS) | 20 | 192.168.20.10 |
| VM-APP / VM-BACKUP | Serveurs métiers & sauvegarde Veeam | 50 / 60 | — |

Chaque hôte ESXi monte un Port-Channel LACP (Po11 / Po12, 2×25 Gbps) directement sur CORE-01 et CORE-02, en trunk 802.1Q (VLAN 20, 50, 60).

---

## 📡 Lien avec le NOC

L'architecture est pensée pour répondre aux trois besoins d'un NOC : voir, intervenir, tenir.

| Besoin du NOC | Éléments de l'architecture |
|---|---|
| **Visibilité** (supervision & logs) | Zabbix en SNMPv3 AuthPriv, collecteur Syslog / SIEM centralisé, VLAN 60 dédié au monitoring et aux logs |
| **Intervention sécurisée** (administration) | Bastion d'administration avec MFA et SSHv2, TACACS+ (autorisation par rôle), ACL de management n'autorisant que le bastion, VLAN 20 dédié |
| **Continuité de service** (résilience) | Aucun point unique de défaillance : MLAG, SVL / vPC, LACP, HSRP, NGFW HA, double ISP, vSphere HA / DRS |
| **Reprise** (sauvegarde) | Sauvegardes Veeam sur un VLAN isolé (VLAN 60) |
| **Contrôle des accès** | 802.1X + RADIUS, VLAN de quarantaine 99, segmentation par VLAN |

---

## 🛡️ Sécurité en profondeur — détail des mécanismes

> 🔎 Voir : [Sécurité Defense-in-Depth & VLAN](docs/S%C3%A9curit%C3%A9%20Defense-in-Depth%20%26%20VLAN.png)

Chaque mécanisme est présenté selon trois points : **principe**, **menace couverte** et **mise en œuvre** dans cette architecture.

### 1. Access Layer (L2)

#### 802.1X (EAP-TLS) + RADIUS
- **Principe** : contrôle d'accès par port (IEEE 802.1X). Le poste (*supplicant*) s'authentifie auprès du switch (*authenticator*), qui valide l'identité auprès du serveur RADIUS (*authentication server*). EAP-TLS repose sur une authentification **mutuelle par certificats** : pas de mot de passe à voler ni à deviner.
- **Menace couverte** : branchement d'un équipement non autorisé sur une prise réseau, accès physique non maîtrisé.
- **Mise en œuvre** : activé sur les ports d'accès de SW-ACC-01 à 04 ; le serveur RADIUS est hébergé dans VM-AAA-01 (VLAN 50). Les équipements non conformes ou non authentifiés sont placés dans le **VLAN 99 de quarantaine**, limité à la remédiation.

#### Port Security
- **Principe** : limite le nombre d'adresses MAC autorisées par port (*Max MAC*) et mémorise les adresses légitimes (*Sticky MAC*). En cas de violation, le port peut être coupé ou filtré.
- **Menace couverte** : saturation de la table CAM du switch (*MAC flooding*), substitution d'un poste par un autre équipement, ajout d'un petit switch non déclaré.
- **Mise en œuvre** : sur les ports d'accès, et sur les ports des CPE côté WAN.

#### DHCP Snooping
- **Principe** : le switch distingue les ports *trusted* (uplinks vers le Core, là où se trouvent les vrais serveurs DHCP) des ports *untrusted* (postes). Les réponses DHCP sont rejetées sur les ports untrusted. Le switch construit aussi une **table de bindings** (MAC, IP, VLAN, port).
- **Menace couverte** : faux serveur DHCP (*rogue DHCP*) distribuant une mauvaise passerelle ou un faux DNS, épuisement du pool DHCP (*DHCP starvation*).
- **Mise en œuvre** : ports uplinks vers CORE-01/02 en *trusted* uniquement. La table de bindings alimente ensuite DAI et IPSG.

#### Dynamic ARP Inspection (DAI)
- **Principe** : chaque paquet ARP est comparé à la table de bindings du DHCP Snooping ; un ARP incohérent est rejeté.
- **Menace couverte** : **ARP spoofing / ARP poisoning**, qui permet une attaque *man-in-the-middle* sur le LAN.
- **Mise en œuvre** : activé sur SW-ACC-01 à 04, s'appuie sur les bindings DHCP Snooping.

#### IP Source Guard (IPSG)
- **Principe** : filtre le trafic entrant sur un port en n'autorisant que le couple IP / MAC présent dans la table de bindings.
- **Menace couverte** : **usurpation d'adresse IP** (*IP spoofing*), contournement de règles de filtrage basées sur l'IP.
- **Mise en œuvre** : activé sur les ports d'accès, complète DHCP Snooping et DAI.

#### BPDU Guard & Root Guard
- **Principe** : *BPDU Guard* désactive (*err-disable*) un port d'accès qui reçoit une BPDU, alors qu'aucun switch ne devrait y être connecté. *Root Guard* empêche un port de laisser un switch inconnu devenir racine du Spanning Tree.
- **Menace couverte** : manipulation du Spanning Tree, switch pirate devenant *root bridge* et captant le trafic, boucles L2 créées par erreur.
- **Mise en œuvre** : BPDU Guard sur les ports d'accès et les ports CPE ; Root Guard sur les ports qui ne doivent jamais mener vers la racine.

#### Storm Control
- **Principe** : fixe un seuil de trafic *broadcast / multicast* (et unicast inconnu) par port ; au-delà, le trafic excédentaire est limité ou le port coupé.
- **Menace couverte** : tempête de broadcast (boucle, équipement défectueux), déni de service L2.
- **Mise en œuvre** : sur les ports d'accès et sur les ports WAN.

### 2. Collapsed Core (L3)

#### Collapsed Core en SVL / vPC
- **Principe** : les fonctions *Core* et *Distribution* sont fusionnées sur deux équipements virtualisés en un seul (StackWise Virtual / vPC). Les switches d'accès se rattachent aux deux Core par un même Port-Channel LACP, sans lien bloqué par le Spanning Tree.
- **Intérêt** : simplicité d'architecture, bande passante utilisable doublée, bascule sans coupure en cas de panne d'un Core. Peer-link de 2×40G entre CORE-01 et CORE-02.

#### ACL inter-VLAN sur les interfaces SVI
- **Principe** : des listes de contrôle d'accès sont appliquées sur les interfaces virtuelles (SVI) de chaque VLAN pour filtrer le trafic **Est-Ouest** entre VLAN, selon le principe du moindre privilège.
- **Menace couverte** : mouvement latéral d'un attaquant après compromission d'un poste, accès des utilisateurs aux serveurs d'infrastructure ou aux interfaces de gestion.
- **Mise en œuvre** : sur les SVI des VLAN 10 à 60 et 99 ; l'accès aux équipements d'infrastructure est réservé au VLAN d'administration.

#### HSRP authentifié
- **Principe** : HSRP présente aux postes une passerelle virtuelle unique (VIP en .254) portée par deux équipements. L'**authentification** des messages HSRP interdit à un équipement tiers de participer à l'élection.
- **Menace couverte** : panne d'un Core (perte de passerelle) ; équipement pirate se déclarant actif pour détourner le trafic.
- **Mise en œuvre** : CORE-01 actif pour les VLAN 10, 20, 50 ; CORE-02 actif pour les VLAN 30, 40, 60. Chacun est en secours de l'autre.

#### OSPF avec authentification HMAC-SHA-256
- **Principe** : chaque paquet OSPF est signé avec une clé partagée (HMAC-SHA-256). Un voisin qui ne connaît pas la clé ne peut pas établir d'adjacence.
- **Menace couverte** : injection de fausses routes, détournement de trafic, adjacence avec un routeur non autorisé.
- **Mise en œuvre** : sur le segment de transit VLAN 103 (10.0.103.0/29, Area 0) entre FW-01/02 et CORE-01/02, et entre les Core.

#### Control Plane Policing (CoPP)
- **Principe** : le trafic destiné au processeur de l'équipement (protocoles de routage, SSH, SNMP, ICMP, etc.) est classé et limité par une politique de QoS appliquée au plan de contrôle.
- **Menace couverte** : déni de service visant le CPU des Core, qui paralyserait le routage de tout le réseau.
- **Mise en œuvre** : sur CORE-01 et CORE-02.

#### Infrastructure ACL (iACL)
- **Principe** : filtre le trafic destiné aux adresses de l'infrastructure (interfaces des équipements) : seuls les flux attendus sont acceptés (protocoles de routage depuis les voisins connus, gestion depuis le bastion).
- **Menace couverte** : scan, attaque directe ou tentative d'accès aux équipements réseau depuis les VLAN utilisateurs.
- **Mise en œuvre** : sur les Core, en complément de CoPP.

#### VRF & segmentation
- **Principe** : une VRF crée une table de routage virtuelle indépendante, ce qui permet de séparer logiquement des flux sur un même équipement.
- **Menace couverte** : fuite de routes ou de flux entre zones qui doivent rester étanches.
- **Mise en œuvre** : cloisonnement logique au niveau du Core, en complément de la segmentation par VLAN.

#### ACL de management
- **Principe** : l'accès SSHv2 / HTTPS aux équipements réseau et aux ESXi n'est accepté que depuis l'adresse du **bastion d'administration** (192.168.20.10), avec authentification TACACS+.
- **Menace couverte** : accès d'administration depuis un poste compromis, comptes locaux partagés.

### 3. Security Edge (NGFW)

#### Inspection avec état (*Stateful Inspection*) et filtrage inter-zones
- **Principe** : le pare-feu suit l'état de chaque session ; seul le trafic retour d'une connexion légitime est accepté. Les règles s'appliquent entre zones (Outside, Inside, DMZ).
- **Menace couverte** : connexions entrantes non sollicitées, paquets forgés hors session.

#### IPS / IDS & anti-malware
- **Principe** : analyse en profondeur des paquets à la recherche de signatures d'attaques, d'exploits et de charges malveillantes. L'IDS alerte ; l'IPS, placé en coupure, **bloque**.
- **Menace couverte** : exploitation de vulnérabilités, propagation de malwares, communications de commande et contrôle (C2).
- **Mise en œuvre** : inspection sur les flux sortants et, de façon stricte, sur la DMZ.

#### Web Filtering & DNS Filtering
- **Principe** : blocage des catégories d'URL à risque et des domaines malveillants, au niveau de la requête DNS comme de la requête web.
- **Menace couverte** : phishing, sites de distribution de malwares, domaines C2, exfiltration via DNS.
- **Mise en œuvre** : les requêtes DNS externes relayées par les VM DNS traversent le NGFW avec DNS Filtering actif.

#### SSL/TLS Inspection
- **Principe** : le pare-feu déchiffre les flux HTTPS sortants, les inspecte (IPS, anti-malware, filtrage), puis les rechiffre vers la destination. Il agit comme intermédiaire avec un certificat d'autorité interne déployé sur les postes.
- **Menace couverte** : menaces dissimulées dans le trafic chiffré.
- **Point d'attention** : certaines catégories (santé, banque) et certains flux sensibles sont généralement exclus du déchiffrement pour des raisons légales et de confidentialité.

#### Application Control (App-ID)
- **Principe** : identification des applications au niveau L7 indépendamment du port utilisé, ce qui permet d'écrire des règles par application et non par numéro de port.
- **Mise en œuvre** : identification des flux **Microsoft 365** légitimes (Exchange, Teams, SharePoint, OneDrive) pour les autoriser sélectivement.

#### NAT / PAT
- **Principe** : *SNAT* pour la sortie des réseaux privés vers Internet ; *DNAT* pour publier un service de la DMZ.
- **Intérêt** : masquage de l'adressage interne, publication contrôlée du reverse proxy.

#### Haute disponibilité Active-Passive & Dual-ISP
- **Principe** : le pare-feu passif reprend la main si l'actif tombe, grâce à la synchronisation d'état (sessions, tables) par les liens HA1 et HA2 ; le basculement est annoncé en moins d'une seconde. Le basculement entre ISP s'appuie sur **IP SLA**, qui sonde la disponibilité du chemin.
- **Menace couverte** : panne matérielle du pare-feu, panne d'un opérateur.

### 4. WAN & Transit

- **Isolation VLAN WAN1 / WAN2** : les deux transits opérateurs restent séparés au niveau L2 sur les WAN-SW, sans routage sur ces switches : la décision de routage et de sécurité revient au NGFW.
- **ACL BGP / Edge sur les CPE** : seuls les flux de routage et de gestion attendus sont acceptés, ce qui réduit la surface d'attaque exposée à l'opérateur.
- **Storm Control, BPDU Guard, Port-Security sur les ports CPE** : protège la couche de transit contre les boucles, les BPDU parasites et les branchements non autorisés.
- **MLAG (peer-link 2×40G)** : les deux switches de transit forment un cluster ; la perte de l'un n'interrompt aucun accès.

### 5. Data Center virtualisé

#### Segmentation VLAN 50 / 60
- Les serveurs d'infrastructure (VLAN 50) sont séparés des services de **supervision, logs et sauvegarde** (VLAN 60). La compromission d'un serveur applicatif ne donne pas accès directement aux journaux ni aux sauvegardes.

#### vSphere Distributed Switch en LACP
- **Principe** : un switch virtuel distribué est géré de façon centralisée et reçoit les VLAN en trunk 802.1Q via un Port-Channel LACP vers les deux Core.
- **Intérêt** : politique réseau homogène sur les deux hôtes, redondance des liens (2×25G par hôte), pas de switch intermédiaire.

#### Bastion d'administration, TACACS+ et RADIUS
- **Bastion** : point de rebond unique avec MFA et SSHv2 pour administrer équipements réseau et ESXi ; les sessions y sont tracées.
- **TACACS+** : authentification, **autorisation par rôle** (RBAC) et traçabilité des commandes saisies sur les équipements réseau.
- **RADIUS** : authentification des équipements et utilisateurs en 802.1X.

#### Supervision SNMPv3 (AuthPriv)
- **Principe** : SNMPv3 en mode *AuthPriv* garantit l'authentification et le chiffrement des échanges de supervision, contrairement à SNMPv1/v2c dont la *community string* circule en clair.
- **Mise en œuvre** : Zabbix interroge les équipements en SNMPv3 depuis le VLAN 60.

#### Journalisation centralisée & sauvegarde isolée
- **Syslog / SIEM** : collecte des journaux des équipements réseau et du NGFW pour corrélation et investigation.
- **Veeam sur VLAN 60** : flux de sauvegarde isolés, ce qui protège les sauvegardes d'une compromission du réseau serveurs.

#### Haute disponibilité vSphere
- **vSphere HA** redémarre automatiquement les VM d'un hôte défaillant sur l'autre hôte ; **DRS** répartit la charge entre les hôtes ; **vMotion** permet de déplacer des VM à chaud.

#### Interfaces de gestion matérielles (iLO / iDRAC)
- Accès SSH uniquement, filtré par ACL, depuis le bastion.

### 6. DMZ isolée

- **Isolation totale du LAN (Deny DMZ → LAN)** : aucun flux initié depuis la DMZ ne peut atteindre les VLAN internes (10 à 60). Si un serveur exposé est compromis, l'attaquant reste enfermé dans la DMZ.
- **Reverse Proxy / WAF avec terminaison TLS** : les clients ne dialoguent jamais directement avec le serveur web ; le WAF filtre les attaques applicatives (injections, XSS) avant la transmission au serveur.
- **Inspection IPS stricte sur le NGFW** : tout le trafic vers et depuis la DMZ traverse le pare-feu.
- **Double rattachement LACP sur les DMZ-SW** : redondance des liens et des switches (MLAG).

---

## 🎯 Menaces et contrôles associés

| Menace | Contrôles principaux |
|---|---|
| Équipement non autorisé branché au réseau | 802.1X (EAP-TLS), Port Security, VLAN 99 de quarantaine |
| Faux serveur DHCP / épuisement du pool | DHCP Snooping |
| ARP spoofing / man-in-the-middle | DAI (basé sur DHCP Snooping) |
| Usurpation d'adresse IP | IP Source Guard |
| Manipulation du Spanning Tree / boucles L2 | BPDU Guard, Root Guard, Storm Control |
| Mouvement latéral entre VLAN | ACL inter-VLAN sur SVI, segmentation VLAN / VRF |
| Injection de fausses routes / usurpation de passerelle | OSPF Auth HMAC-SHA-256, HSRP authentifié |
| Déni de service sur les équipements réseau | CoPP, iACL, Storm Control |
| Accès d'administration non autorisé | Bastion + MFA, TACACS+, ACL de management |
| Exploits, malwares, C2 | IPS/IDS, anti-malware, Web & DNS Filtering, SSL/TLS Inspection |
| Compromission d'un serveur exposé | DMZ isolée (Deny DMZ → LAN), WAF, IPS |
| Écoute de la supervision | SNMPv3 AuthPriv |
| Perte de journaux ou de sauvegardes | Syslog / SIEM centralisé, Veeam sur VLAN isolé |
| Panne d'un équipement ou d'un opérateur | MLAG, SVL / vPC, LACP, HSRP, NGFW HA, Dual-ISP, vSphere HA |

---

## ☁️ Connectivité hybride Microsoft 365

> 🔎 Voir : [Connectivité Hybride M365](docs/Connectivit%C3%A9%20Hybride%20M365.png)

Parcours d'un flux utilisateur vers Microsoft 365 :

1. **DNS & authentification** : les postes interrogent les VM AD / DNS / DHCP (VLAN 50) via le Collapsed Core. Les requêtes DNS externes traversent le NGFW avec DNS Filtering.
2. **Routage sortant** : le trafic HTTPS (TCP 443) et Teams (UDP 3478-3481) est routé par le Core vers l'interface *Inside* du cluster NGFW.
3. **Inspection** : App-ID identifie les flux Microsoft 365 légitimes, le Web Filtering s'applique au reste du trafic web, puis le SNAT est appliqué.
4. **Sortie redondante Dual-ISP** : le trafic passe par WAN-SW-01/02 et sort via CPE-01 (ISP 1), avec basculement automatique vers CPE-02 (ISP 2).

---

## 🛠️ Compétences démontrées

- Conception d'architecture réseau d'entreprise (Collapsed Core, WAN redondant, DMZ)
- Haute disponibilité : MLAG, SVL / vPC, HSRP, cluster NGFW, IP SLA
- Segmentation et plan d'adressage VLAN / VRF
- Durcissement L2 / L3 (802.1X, DHCP Snooping, DAI, IPSG, CoPP, OSPF Auth)
- Sécurité périmétrique : NGFW, IPS/IDS, filtrage Web/DNS, inspection SSL/TLS
- Intégration d'un Data Center virtualisé (vSphere, vDS, LACP)
- Conception orientée supervision et exploitation (NOC) : SNMPv3, Syslog/SIEM, bastion, AAA
- Documentation technique d'architecture (schémas multi-vues, plan d'adressage, matrices de contrôles)

---

## 📂 Structure du dossier

```text
lab-03/
├── README.md
├── Architecture_CollapsedCore_DataCenter_v3.drawio.pdf
└── docs/
    ├── Topologie Globale & Data Center.png
    ├── Détail WAN-Transit & NGFW-DMZ.png
    ├── Détail Core-ESXi & Access.png
    ├── Sécurité Defense-in-Depth & VLAN.png
    └── Connectivité Hybride M365.png
```

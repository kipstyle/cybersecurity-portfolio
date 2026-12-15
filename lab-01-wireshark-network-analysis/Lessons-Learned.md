# Leçons apprises — Lab 1

## Difficultés techniques rencontrées

### 1. Confusion sur le type de réseau VirtualBox (Internal Network vs Host-only)

La configuration initiale utilisait « Internal Network » (intnet), qui n'a pas de serveur DHCP intégré, provoquant des blocages indéfinis au démarrage sur `systemd-networkd-wait-online`.

**Solution** : passage au réseau Host-only intégré de VirtualBox, qui fournit un serveur DHCP fonctionnel par défaut — aucune configuration DHCP manuelle avec `VBoxManage` n'est nécessaire.

### 2. kdump-tools bloquant le démarrage sur une VM avec peu de RAM

L'environnement live de l'installateur s'est bloqué sur `kdump-tools.service` au démarrage, ce qui correspond à des problèmes connus sur les VM disposant de peu de RAM.

**Solution** : augmentation temporaire de la RAM à 2 Go pendant l'installation, puis retour à 1 Go après l'installation.

### 3. Le réseau Host-only n'a pas d'accès Internet par conception

Après le passage au Host-only pour isoler le lab, `apt update` a échoué avec des erreurs de résolution DNS.

**Solution** : ajout d'une seconde carte réseau en NAT pour l'accès à Internet, en gardant le trafic du lab isolé sur la carte Host-only — une bonne analogie concrète de la segmentation réseau.

### 4. Erreur de syntaxe YAML Netplan

Tentative de configuration d'une IP statique avec `dhcp4: [IP/masque]`, ce qui est invalide — `dhcp4` attend un booléen, et les adresses statiques se placent sous une clé `addresses` distincte.

YAML corrigé :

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

### 5. Connexion SSH refusée lors du transfert de fichiers depuis Kali

`scp` depuis l'hôte Windows vers Kali a échoué avec « Connection refused » — Kali est livrée avec `openssh-server` installé mais désactivé par défaut.

**Solution** : `sudo systemctl enable ssh --now`.

---

## Points clés à retenir

- Les choix d'architecture réseau dans VirtualBox (Internal vs Host-only vs NAT) ont de réelles conséquences opérationnelles — la même leçon s'applique à la segmentation réseau en production.
- Les environnements à faibles ressources font apparaître de vrais scénarios de dépannage (kdump-tools) qui n'apparaîtraient pas sur des systèmes mieux dotés — une pratique de débogage précieuse.
- La rigueur de documentation (conventions de nommage des pcap/captures d'écran) a rendu la rédaction de ce README nettement plus rapide.

---

## Ce que je ferais différemment la prochaine fois

- Préconfigurer la double carte réseau (Host-only + NAT) dès le départ pour éviter la reconfiguration en cours de lab.
- Désactiver `kdump-tools` de manière préventive sur les VM de lab avant l'installation.

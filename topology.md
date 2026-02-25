# Architecture Réseau d'Entreprise

Ce document détaille la topologie et le plan d'adressage du réseau simulé.

## 🏗️ Schéma de l'Architecture
![Diagramme de Topologie](network_topology.png)

Le réseau est structuré autour d'un cœur Cisco avec une segmentation stricte par VLAN et une intégration de services automatisés.

### 1. HQ-Router (Cœur de Réseau)
- **Rôle** : Passerelle Border, NAT, et Routage Inter-VLAN.
- **Interfaces** :
  - `Fa0/0` : WAN (DHCP via GNS3 VM) - Accès Internet.
  - `Fa0/1` : Trunk vers le Switch Office (VLANs 10, 20, 30).
  - `Fa1/0` : Lien vers VPN-Router (`192.168.2.1/30`).
- **Gestion** : Accessible via l'IP Cloud `192.168.231.131`.

### 2. VPN-Router (Passerelle Distante)
- **Rôle** : Gestion des tunnels sécurisés et accès branche.
- **Adressage** : `192.168.2.2/30` (Lien HQ).
- **Service** : Crypto Map IPSec configurée sur `Fa0/0`.

### 3. Services-Router (DHCP & DNS)
- **Rôle** : Serveur de services réseau centralisé.
- **Adressage** : `192.168.10.10/24` (VLAN 10).
- **Fonctions** :
  - Pools DHCP pour les VLANs 10, 20 et 30.
  - Résolution DNS (Forwarding 8.8.8.8).

### 4. Office-Switch (Distribution L2)
- **Rôle** : Segmentation et distribution.
- **Segmentation VLAN** :
  - **VLAN 10 (Management)** : `192.168.10.0/24` (Services-Router + Admin).
  - **VLAN 20 (Employés)** : `192.168.20.0/24`.
  - **VLAN 30 (Invités)** : `192.168.30.0/24`.

---

## 📡 Plan d'Adressage IP

| Équipement | Interface | IP Adresse | Passerelle |
| :--- | :--- | :--- | :--- |
| **HQ-Router** | Fa0/0 (WAN) | DHCP (Cloud) | GNS3 VM GW |
| **HQ-Router** | Fa0/1.10 | 192.168.10.1 | - |
| **VPN-Router** | Fa0/0 | 192.168.2.2 | 192.168.2.1 |
| **Services-Router** | Fa0/0 | 192.168.10.10 | 192.168.10.1 |
| **PC1 (VPCS)** | eth0 | DHCP | 192.168.20.1 |

---

## 🛡️ Logique d'Autoguérison (Python)
Le script `self_healing.py` assure la haute disponibilité :
- **Interfaces** : Réactivation automatique des ports IP-assignés si éteints accidentellement.
- **VPN** : Détection de l'état des Crypto Maps et réinitialisation ISAKMP si nécessaire.
- **Services** : Vérification de la présence des pools DHCP sur le routeur de services.

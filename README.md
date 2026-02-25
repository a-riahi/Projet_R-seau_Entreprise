# Réseau d'Entreprise Auto-Correcteur (Self-Healing)

Ce dépôt contient une simulation complète de réseau d'entreprise sous GNS3, dotée de capacités de surveillance et d'autoguérison automatisées via Python et Netmiko.

## 🏗️ Architecture
Le réseau repose sur une architecture à 3 routeurs Cisco IOS :
- **HQ-Router** : Passerelle centrale avec NAT Overload et pont de gestion (Management Bridge) vers l'hôte.
- **VPN-Router** : Routeur de succursale avec configuration VPN Site-à-Site (Crypto Maps).
- **Services-Router** : Routeur Cisco IOS dédié fournissant les services DHCP et DNS pour l'ensemble du réseau interne.
- **Office-Switch** : Commutateur L2 gérant la segmentation par VLAN (Audit, Employés, Invités).

## 🚀 Fonctionnalités Clés
- **Autoguérison Automatisée** : Un script Python surveille en continu l'état de tous les équipements réseau.
- **Récupération Auto** : Détecte et réactive automatiquement les interfaces "administratively down" qui possèdent une configuration IP.
- **Surveillance VPN** : Vérifie la validité des liens VPN (Crypto Maps) et réinitialise les associations de sécurité (SA) en cas de défaillance.
- **Validation des Services** : S'assure que les pools DHCP sont présents et opérationnels sur le routeur de services.
- **Segmentation VLAN** : Séparation L2/L3 propre pour le Management (VLAN 10), les Employés (VLAN 20) et les Invités (VLAN 30).

## 📂 Structure du Projet
- `configs/` : Fichiers `running-config` finaux et vérifiés pour tous les routeurs Cisco.
- `automation/` : 
  - `self_healing.py` : Le moteur d'automatisation principal.
  - `requirements.txt` : Dépendances Python nécessaires.
- `topology.md` : Plan d'adressage IP détaillé et carte de l'architecture.

## 🛠️ Utilisation

### 1. Prérequis
- Environnement GNS3 avec des images Cisco 7200.
- Python 3.x installé sur l'hôte.
- Installation des dépendances : `pip install -r automation/requirements.txt`

### 2. Configuration de la Gestion (Hôte Windows)
Pour gérer les sous-réseaux internes depuis votre PC Windows, ajoutez les routes suivantes (en mode Administrateur) :
```cmd
route add 192.168.2.0 mask 255.255.255.252 192.168.231.131
route add 192.168.10.0 mask 255.255.255.0 192.168.231.131
route add 192.168.20.0 mask 255.255.255.0 192.168.231.131
route add 192.168.30.0 mask 255.255.255.0 192.168.231.131
```

### 3. Lancement de l'Automatisation
```bash
python automation/self_healing.py
```

## 📝 Logique d'Autoguérison
Le script effectue un cycle de vérification de santé :
1. **Accessibilité** : Test de ping simple pour vérifier le chemin de gestion.
2. **Santé des Interfaces** : Détecte si des interfaces physiques critiques ont été éteintes et réapplique `no shutdown`.
3. **Santé du VPN** : Valide que les crypto maps sont actives sur les interfaces.
4. **Santé des Services** : Valide que les pools DHCP sont configurés et fonctionnels.

---
*Projet réalisé dans le cadre d'une simulation de réseau d'entreprise automatisé.*

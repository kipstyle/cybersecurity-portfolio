# Projet 17 — Contrôle d'accès basé sur les rôles (RBAC) avec Keycloak

TP Master 2 Cybersécurité et Sécurité des SI — Ibrahima FAYE.

Architecture RBAC centralisée : **Keycloak** (realm `Entreprise-RBAC`) délivre des jetons JWT
contenant les rôles ; une **API Flask** applique la matrice RBAC ; un **script d'audit**
détecte les conflits de séparation des tâches (SoD) et les comptes orphelins.

```
Utilisateur --(OIDC, mot de passe)--> Keycloak --(JWT + realm_access.roles)--> API Flask :5000 --> 200 / 403
```

## Contenu

| Fichier | Rôle |
|---|---|
| `roles.json` | Politique : ressources, rôles/permissions, fonctions (groupes), règles SoD |
| `users.json` | Affectation utilisateur → fonction (régénéré par `setup_users.py`) |
| `setup_keycloak.py` | Crée les 7 rôles et fait de `employe` le rôle par défaut du realm |
| `setup_groups.py` | Crée les 7 groupes (fonctions) et leur associe les rôles |
| `setup_users.py` | Crée les 7 utilisateurs de test et les rattache à leur groupe |
| `assign_users.py` | Réaffecte les utilisateurs aux groupes (mobilité) |
| `app.py` | API protégée `GET/POST /api/<ressource>` (GET = `r`, POST = `rw`) |
| `audit.py` | Rapport d'audit : rôles effectifs, comptes orphelins/désactivés, conflits SoD |
| `docs/Rapport_TP17_RBAC_Keycloak.odt` | Rapport complet avec captures d'écran |

## Prérequis

- Keycloak lancé sur `http://localhost:8080`, par exemple :
  `docker run -p 8080:8080 -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=... quay.io/keycloak/keycloak:latest start-dev`
- Un realm `Entreprise-RBAC` créé dans la console, et un client public `app-entreprise`
  avec *Direct access grants* activé (voir §6 du rapport).
- Python 3.10+ : `pip install -r requirements.txt`

## Utilisation

```bash
cp .env.example .env        # puis éditer les mots de passe
set -a; source .env; set +a

python setup_keycloak.py    # 1. rôles + rôle par défaut
python setup_groups.py      # 2. groupes -> rôles
python setup_users.py       # 3. utilisateurs + affectation
python app.py &             # 4. API sur 127.0.0.1:5000

# Test (exemple : alice)
TOKEN=$(curl -s -d client_id=app-entreprise -d username=alice -d "password=$USER_PASSWORD" \
  -d grant_type=password $KC_URL/realms/Entreprise-RBAC/protocol/openid-connect/token | jq -r .access_token)
curl -i -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/api/rh        # 200
curl -i -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/api/compta    # 403

python audit.py             # 5. audit RBAC / SoD
```

## Matrice RBAC

| Rôle | public | rh | compta | commercial | it | audit |
|---|---|---|---|---|---|---|
| employe | r | | | | | |
| rh | r | rw | | | | |
| comptable | r | | rw | | | |
| resp_compta | r | | r | | | |
| commercial | r | | | rw | | |
| admin_it | r | | | | rw | |
| auditeur | r | r | r | r | r | rw |

Conflits SoD surveillés : comptable+resp_compta, admin_it+auditeur, rh+admin_it, comptable+admin_it.

## Limites connues (voir REC-05 / REC-06 du rapport)

- Keycloak en `start-dev` (HTTP) : à remplacer par HTTPS en production.
- `app.py` décode le JWT **sans vérifier la signature** (`verify_signature: False`) : acceptable pour le TP,
  à corriger en production (vérification via la clé publique JWKS du realm, `iss`, `aud`, `exp`).
- Les mots de passe ne sont plus codés en dur : ils sont lus dans les variables d'environnement.

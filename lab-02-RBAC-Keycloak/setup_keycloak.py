import os
import json
import requests

KC_URL = os.environ.get("KC_URL", "http://localhost:8080")
REALM = "Entreprise-RBAC"

# 1. Authentification Admin
r = requests.post(f"{KC_URL}/realms/master/protocol/openid-connect/token", data={
    "client_id": "admin-cli",
    "username": os.environ.get("KC_ADMIN_USER", "admin"),
    "password": os.environ["KC_ADMIN_PASSWORD"],
    "grant_type": "password"
})
headers = {
    "Authorization": f"Bearer {r.json()['access_token']}",
    "Content-Type": "application/json"
}

# 2. Lecture de votre fichier roles.json
with open("roles.json", "r", encoding="utf-8") as f:
    config = json.load(f)

# 3. Création des 7 rôles dans Keycloak
for role_name, details in config["roles"].items():
    payload = {
        "name": role_name,
        "description": f"{details['desc']} | Perms: {details['perms']}"
    }
    res = requests.post(f"{KC_URL}/admin/realms/{REALM}/roles", json=payload, headers=headers)
    if res.status_code == 201:
        print(f"[OK] Rôle '{role_name}' créé ({details['desc']})")
    elif res.status_code == 409:
        print(f"[EXISTE] Rôle '{role_name}' déjà présent")
    else:
        print(f"[ERREUR] {role_name} : {res.text}")

# 4. Définir 'base_role' ("employe") comme rôle par défaut du Realm
base_role = config.get("base_role")
if base_role:
    role_obj = requests.get(f"{KC_URL}/admin/realms/{REALM}/roles/{base_role}", headers=headers).json()
    res_def = requests.post(
        f"{KC_URL}/admin/realms/{REALM}/roles/default-roles-{REALM.lower()}/composites",
        json=[role_obj],
        headers=headers
    )
    if res_def.status_code in (200, 204):
        print(f"[OK] Rôle de base '{base_role}' associé automatiquement à tous les futurs utilisateurs.")
import json
import os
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

# 3. Création des groupes et liaison avec les rôles
for group_name, roles_list in config["functions"].items():
    # Création du groupe
    res = requests.post(f"{KC_URL}/admin/realms/{REALM}/groups", json={"name": group_name}, headers=headers)
    if res.status_code == 201:
        print(f"[OK] Groupe '{group_name}' créé.")
    elif res.status_code == 409:
        print(f"[EXISTE] Groupe '{group_name}' déjà présent.")
    else:
        print(f"[ERREUR] {group_name} : {res.text}")
        continue

    # Récupération de l'ID du groupe créé
    groups = requests.get(f"{KC_URL}/admin/realms/{REALM}/groups?search={group_name}", headers=headers).json()
    group_id = next(g["id"] for g in groups if g["name"] == group_name)

    # Association des rôles au groupe
    roles_to_assign = []
    for r_name in roles_list:
        role_obj = requests.get(f"{KC_URL}/admin/realms/{REALM}/roles/{r_name}", headers=headers).json()
        roles_to_assign.append(role_obj)

    if roles_to_assign:
        res_map = requests.post(
            f"{KC_URL}/admin/realms/{REALM}/groups/{group_id}/role-mappings/realm",
            json=roles_to_assign,
            headers=headers
        )
        if res_map.status_code == 204:
            print(f"   -> Rôles associés à '{group_name}' : {roles_list}")

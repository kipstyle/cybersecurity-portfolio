import json
import os
import requests

KC_URL = os.environ.get("KC_URL", "http://localhost:8080")
REALM = "Entreprise-RBAC"

# Associez ici VOS noms d'utilisateurs Keycloak aux fonctions de roles.json
AFFECTATIONS = {
    "alice":   "Gestionnaire RH",
    "bob":     "Comptable",
    "claire":  "Responsable comptable",
    "david":   "Commercial",
    "charlie": "Administrateur IT",
    "eve":     "Auditeur",
    "paul":    "Employe"
}

r = requests.post(f"{KC_URL}/realms/master/protocol/openid-connect/token", data={
    "client_id": "admin-cli",
    "username": os.environ.get("KC_ADMIN_USER", "admin"),
    "password": os.environ["KC_ADMIN_PASSWORD"],
    "grant_type": "password"
})
headers = {"Authorization": f"Bearer {r.json()['access_token']}", "Content-Type": "application/json"}

# Récupération des groupes et utilisateurs existants
groups = {g["name"]: g["id"] for g in requests.get(f"{KC_URL}/admin/realms/{REALM}/groups", headers=headers).json()}
users = {u["username"]: u["id"] for u in requests.get(f"{KC_URL}/admin/realms/{REALM}/users", headers=headers).json()}

users_json = {}
for uname, func_name in AFFECTATIONS.items():
    if uname not in users:
        print(f"[IGNORÉ] Utilisateur '{uname}' introuvable dans Keycloak.")
        continue
    if func_name not in groups:
        print(f"[ERREUR] Groupe '{func_name}' introuvable dans Keycloak.")
        continue

    res = requests.put(f"{KC_URL}/admin/realms/{REALM}/users/{users[uname]}/groups/{groups[func_name]}", headers=headers)
    if res.status_code == 204:
        print(f"[OK] '{uname}' -> ajouté au groupe '{func_name}'")
        users_json[uname] = {"function": func_name}

with open("users.json", "w", encoding="utf-8") as f:
    json.dump(users_json, f, indent=2, ensure_ascii=False)
print("[OK] Fichier users.json mis à jour.")

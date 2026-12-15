import json
import os
import requests

KC_URL = os.environ.get("KC_URL", "http://localhost:8080")
REALM = "Entreprise-RBAC"

# Liste des utilisateurs de test à créer (1 par fonction de roles.json)
UTILISATEURS_TEST = [
    {"username": "alice",   "firstName": "Alice",   "lastName": "Martin",  "function": "Gestionnaire RH"},
    {"username": "bob",     "firstName": "Bob",     "lastName": "Dupont",  "function": "Comptable"},
    {"username": "claire",  "firstName": "Claire",  "lastName": "Bernard", "function": "Responsable comptable"},
    {"username": "david",   "firstName": "David",   "lastName": "Moreau",  "function": "Commercial"},
    {"username": "charlie", "firstName": "Charlie", "lastName": "Petit",   "function": "Administrateur IT"},
    {"username": "eve",     "firstName": "Eve",     "lastName": "Leroy",   "function": "Auditeur"},
    {"username": "paul",    "firstName": "Paul",    "lastName": "Durand",  "function": "Employe"}
]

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

# 2. Récupération des groupes existants dans Keycloak
groups_kc = requests.get(f"{KC_URL}/admin/realms/{REALM}/groups", headers=headers).json()
group_map = {g["name"]: g["id"] for g in groups_kc}

users_json_data = {}

for u in UTILISATEURS_TEST:
    uname = u["username"]
    fn = u["function"]

    # Création de l'utilisateur
    payload = {
        "username": uname,
        "firstName": u["firstName"],
        "lastName": u["lastName"],
        "email": f"{uname}@entreprise.local",
        "emailVerified": True,
        "enabled": True,
        "credentials": [{"type": "password", "value": os.environ["USER_PASSWORD"], "temporary": False}]
    }
    res = requests.post(f"{KC_URL}/admin/realms/{REALM}/users", json=payload, headers=headers)
    if res.status_code == 201:
        print(f"[OK] Utilisateur '{uname}' créé.")
    elif res.status_code == 409:
        print(f"[EXISTE] Utilisateur '{uname}' déjà présent.")
    else:
        print(f"[ERREUR] {uname} : {res.text}")
        continue

    # Récupération de l'ID utilisateur
    u_list = requests.get(f"{KC_URL}/admin/realms/{REALM}/users?username={uname}", headers=headers).json()
    uid = u_list[0]["id"]

    # Affectation au groupe correspondant à sa fonction
    if fn in group_map:
        gid = group_map[fn]
        res_grp = requests.put(f"{KC_URL}/admin/realms/{REALM}/users/{uid}/groups/{gid}", headers=headers)
        if res_grp.status_code == 204:
            print(f"   -> '{uname}' ajouté au groupe '{fn}'")
    else:
        print(f"   [ATTENTION] Groupe '{fn}' introuvable dans Keycloak.")

    # Préparation du fichier users.json (compatible avec rbac.py)
    users_json_data[uname] = {"function": fn}

# 3. Sauvegarde de users.json
with open("users.json", "w", encoding="utf-8") as f:
    json.dump(users_json_data, f, indent=2, ensure_ascii=False)
print("\n[OK] Fichier 'users.json' généré avec succès.")

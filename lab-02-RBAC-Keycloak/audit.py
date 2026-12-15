import os
import datetime
import requests

KC_URL = os.environ.get("KC_URL", "http://localhost:8080")
REALM = "Entreprise-RBAC"
VALID_ROLES = {"employe", "rh", "comptable", "resp_compta", "commercial", "admin_it", "auditeur"}

SOD_RULES = [
    ("SoD-01", "comptable", "resp_compta", "Saisie et validation comptable cumulées"),
    ("SoD-02", "admin_it",  "auditeur",    "Administration IT et audit cumulés"),
    ("SoD-03", "rh",        "admin_it",    "Gestion RH et administration IT cumulées"),
    ("SoD-04", "comptable", "admin_it",    "Comptabilité et administration IT cumulées")
]

r = requests.post(f"{KC_URL}/realms/master/protocol/openid-connect/token", data={
    "client_id": "admin-cli",
    "username": os.environ.get("KC_ADMIN_USER", "admin"),
    "password": os.environ["KC_ADMIN_PASSWORD"],
    "grant_type": "password"
})
r.raise_for_status()
headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

users = requests.get(f"{KC_URL}/admin/realms/{REALM}/users", headers=headers).json()
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

print("=========================================================================")
print(f" RAPPORT D'AUDIT RBAC — REALM '{REALM}' ({now})")
print("=========================================================================")

constats = []

for u in sorted(users, key=lambda x: x["username"]):
    uname = u["username"]
    uid = u["id"]
    enabled = u.get("enabled", False)

    groups = [g["name"] for g in requests.get(f"{KC_URL}/admin/realms/{REALM}/users/{uid}/groups", headers=headers).json()]
    eff_roles = {
        role["name"] for role in requests.get(
            f"{KC_URL}/admin/realms/{REALM}/users/{uid}/role-mappings/realm/composite",
            headers=headers
        ).json()
        if role["name"] in VALID_ROLES
    }

    statut_compte = "ACTIF" if enabled else "DESACTIVE"
    print(f"- {uname:<10} | Statut: {statut_compte:<9} | Groupes: {str(groups):<26} | Rôles: {sorted(eff_roles)}")

    if enabled and not groups:
        constats.append(("ELEVEE", uname, "Compte actif sans aucun groupe métier attribué"))
    if not enabled and groups:
        constats.append(("CRITIQUE", uname, f"Compte désactivé conservant des groupes : {groups}"))
    for code, r1, r2, desc in SOD_RULES:
        if r1 in eff_roles and r2 in eff_roles:
            constats.append(("CRITIQUE", uname, f"Conflit {code} ({r1} + {r2}) : {desc}"))

print("\n--- CONSTATS DE CONFORMITE & SEPARATION DES TACHES (SoD) ---")
if not constats:
    print("[OK] CONFORME : 0 conflit SoD actif, 0 compte orphelin.")
else:
    for gravite, cible, msg in constats:
        print(f"[ALERTE {gravite}] Utilisateur '{cible}' -> {msg}")
print("=========================================================================")

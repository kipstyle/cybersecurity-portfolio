
import json
from flask import Flask, request, jsonify
import jwt

app = Flask(__name__)

# Chargement dynamique de votre politique RBAC
with open("roles.json", "r", encoding="utf-8") as f:
    POLICY = json.load(f)

def check_access(ressource, mode_requis="r"):
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None, (jsonify({"erreur": "Jeton manquant"}), 401)
    
    token = auth_header.split(" ")[1]
    payload = jwt.decode(token, options={"verify_signature": False})
    user = payload.get("preferred_username", "inconnu")
    user_roles = payload.get("realm_access", {}).get("roles", [])

    # Vérifie si l'un des rôles de l'utilisateur donne le droit ('r' ou 'rw') sur la ressource
    autorise = False
    for role in user_roles:
        if role in POLICY["roles"]:
            perms = POLICY["roles"][role]["perms"]
            if ressource in perms and mode_requis in perms[ressource]:
                autorise = True
                break

    if not autorise:
        return None, (jsonify({
            "statut": "403 ACCES REFUSE",
            "utilisateur": user,
            "ressource": ressource,
            "mode_demande": mode_requis,
            "roles_utilisateur": user_roles
        }), 403)

    return user, None

@app.route("/api/<ressource>", methods=["GET", "POST"])
def acces_ressource(ressource):
    if ressource not in POLICY["resources"]:
        return jsonify({"erreur": "Ressource inconnue"}), 404
    
    # GET demande le droit 'r', POST demande le droit 'rw'
    mode = "w" if request.method == "POST" else "r"
    user, err = check_access(ressource, mode)
    if err:
        return err

    return jsonify({
        "statut": "200 OK",
        "utilisateur": user,
        "ressource": ressource,
        "description": POLICY["resources"][ressource],
        "action": "Ecriture/Modification" if mode == "w" else "Lecture"
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)

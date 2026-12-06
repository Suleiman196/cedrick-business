from werkzeug.security import generate_password_hash
mdp = input("Choisissez votre mot de passe (6 caracteres minimum) : ").strip()
if len(mdp) < 6:
    raise SystemExit("Trop court, recommencez.")
open("motdepasse.txt", "w").write(generate_password_hash(mdp))
print("Mot de passe enregistre")

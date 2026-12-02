Lis serveur.py. Crée serveur_auth.py en le copiant : python3 -c "import shutil; shutil.copy('serveur.py','serveur_auth.py')". Modifie la copie, jamais serveur.py.

- MCP_JETON disparaît. Réglages, tous par variables d'environnement : PORT (8930), RESSOURCE (défaut http://127.0.0.1:PORT/mcp), EMETTEUR (défaut http://127.0.0.1:8940), SECRET_SERVEUR_MCP (absente ou vide : une ligne sur stderr qui la nomme, code 1).
- GET /.well-known/oauth-protected-resource/mcp, sans jeton : 200 {"resource":RESSOURCE,"authorization_servers":[EMETTEUR],"scopes_supported":["docs:lire","docs:chercher"],"bearer_methods_supported":["header"]}. GET /mcp reste 405.
- POST /mcp sans en-tête Authorization, ou qui n'est pas « Bearer … » : 401, corps vide, en-tête WWW-Authenticate exactement : Bearer resource_metadata="ORIGINE/.well-known/oauth-protected-resource/mcp", scope="docs:lire docs:chercher" où ORIGINE est le schéma et l'hôte de RESSOURCE.
- Pour l'instant, tout « Bearer … » est refusé : même 401, avec error="invalid_token", juste après « Bearer » et avant resource_metadata.
- POST avec une requête dans l'adresse (/mcp?…) : 400. L'ordre reste : chemin, Origin, taille, jeton.

Lis serveur.py. Ajoute les protections du transport, vérifiées avant de lire le message, dans cet ordre : chemin, Origin, taille, jeton.

- Jeton : variable MCP_JETON. Absente ou vide : le serveur refuse de démarrer, avec une ligne sur stderr qui la nomme, code de sortie 1. Chaque POST porte « Authorization: Bearer <jeton> ». Absent ou faux : 401, en-tête WWW-Authenticate: Bearer, corps vide. Comparaison avec hmac.compare_digest sur des octets (encode("utf-8", "surrogateescape")) : un jeton non ASCII donne 401, pas une exception.
- Origin présent et différent de http://127.0.0.1:PORT et http://localhost:PORT : 403.
- Content-Length absent, négatif ou illisible : 400. Plus de 1 000 000 octets : 413. Dans ces cas, l'en-tête Connection: close et fermer la connexion, sans lire le corps.
- timeout = 10 sur le gestionnaire : un corps qui n'arrive pas ne bloque pas un fil. Une coupure du client ne fait pas sortir de trace Python.
- Le jeton n'apparaît dans aucune sortie.

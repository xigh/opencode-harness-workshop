Lis serveur_auth.py. Fais vérifier chaque jeton par le serveur d'autorisation, à chaque POST, sans aucun cache.

- identite(jeton) : POST EMETTEUR/introspect, corps token=… (urllib.parse.urlencode), Authorization: Basic base64("serveur-mcp:" + SECRET_SERVEUR_MCP), délai de 5 secondes, réponse de 65 536 octets au plus, redirections refusées, sans proxy.
- Jeton bon si : active vaut True, iss égal à EMETTEUR, aud égal à RESSOURCE ou liste qui la contient, exp entier (pas un booléen) dans l'avenir, sub et scope chaînes non vides, groupes liste de chaînes. Sinon : 401 avec error="invalid_token".
- Le serveur d'autorisation ne répond pas, répond autre chose que 200, redirige, ou rend autre chose qu'un objet JSON : 503, corps vide, jamais de passage.
- Le jeton reçu ne part nulle part ailleurs et n'est jamais affiché. Un jeton non ASCII donne 401, pas une exception.

Lis client_auth.py. Ne fais confiance à rien de ce qui est découvert. Chaque refus : une ligne sur stderr, code 1 ; le secret n'est envoyé nulle part.

- Même origine = même schéma, même hôte, même port. Refuse : resource_metadata absent ou sur une autre origine que MCP_URL ; « resource » différent de MCP_URL ; MCP_EMETTEUR absent de « authorization_servers » ; « issuer » différent de MCP_EMETTEUR ; authorization_endpoint, token_endpoint ou revocation_endpoint absent ou sur une autre origine que MCP_EMETTEUR ; « S256 » absent de code_challenge_methods_supported.
- L'adresse des métadonnées du serveur d'autorisation se construit à partir de MCP_EMETTEUR, jamais d'une adresse reçue.
- Une seule fonction fait les requêtes HTTP de ce fichier : https:// exigé sauf vers 127.0.0.1, redirections refusées, sans proxy, délai de 10 secondes, 65 536 octets au plus, réponse objet JSON.
- Jeton : access_token chaîne non vide, token_type « Bearer » sans tenir compte de la casse. Sinon refus.

Lis client_auth.py et client.py. Ajoute la vie du jeton. Ne modifie pas client.py.

Méthode : dans client.py, trouve la méthode de ClientMCP par laquelle passe chaque requête HTTP (celle qui appelle l'opener). Dans client_auth.py, une classe fille de ClientMCP la redéfinit : elle appelle la méthode de la classe mère ; si celle-ci lève une erreur d'accès due à un 401, elle renouvelle le jeton, met le nouveau jeton dans self (l'attribut que client.py utilise pour l'en-tête Authorization), reconstruit la même requête avec cet en-tête, et rappelle la méthode de la classe mère une seule fois. Pour savoir si c'est un 401 ou un 403 et lire WWW-Authenticate, attrape urllib.error.HTTPError avant que client.py ne la transforme, ou garde le code et l'en-tête dans l'exception. La révocation de la fin se fait dans un bloc finally de la fonction principale de client_auth.py.


- 401 sur une requête MCP : renouveler une seule fois, puis rejouer la même requête une seule fois. Encore 401 : ErreurAcces.
- Renouveler, pour une personne : POST token_endpoint, grant_type=refresh_token, refresh_token, client_id, resource=MCP_URL ; garder le nouveau refresh_token s'il y en a un. Refusé, ou pas de refresh_token : refaire une seule fois la connexion par le navigateur. Pour un compte de service : redemander un jeton.
- 403 avec error="insufficient_scope" dans WWW-Authenticate : ErreurAcces dont le message contient la portée lue dans l'en-tête. Ni renouvellement, ni nouvelle connexion.
- À la fin, dans tous les cas : s'il y a un refresh_token, POST revocation_endpoint, token=refresh_token, client_id. Un échec de révocation ne change ni la sortie ni le code.

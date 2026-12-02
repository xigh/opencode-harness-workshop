Lis client_auth.py. Dernières protections.

- Le jeton d'accès ne part que vers MCP_URL, sans redirection. Le refresh_token ne part que vers token_endpoint et revocation_endpoint. Le secret ne part que vers token_endpoint.
- Aucun jeton, code, secret ni code_verifier sur stdout ou stderr, même si un serveur les recopie dans une erreur ou un résultat : remplacés par « *** ». (L'adresse affichée par MCP_NAVIGATEUR=afficher est permise : elle ne contient que le code_challenge et le state.)
- Une erreur OAuth reçue du serveur ne montre que son champ error, réduit aux caractères a-z et _, 40 au plus.
- Ctrl-C pendant l'attente : une ligne sur stderr, code 1, serveur de retour fermé. Port de retour déjà pris : une ligne sur stderr, code 1, aucun navigateur ouvert.

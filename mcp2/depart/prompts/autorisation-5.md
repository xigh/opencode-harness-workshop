Lis autorisation.py. Ajoute le renouvellement et la révocation. Une « famille » relie le code, les jetons d'accès et les refresh_token d'une même connexion.

- POST /token, grant_type=refresh_token, refresh_token, client_id (« public »), resource : nouveau jeton d'accès, nouveau refresh_token (8 heures). L'ancien est marqué utilisé et reste gardé jusqu'à son expiration. scope demandé : seulement une partie du scope d'origine, sinon 400 invalid_scope.
- Un refresh_token déjà utilisé : 400 invalid_grant ; toute la famille est révoquée (jetons d'accès et refresh_token). Un autre client, un inconnu, un périmé, une famille révoquée, un compte désactivé : 400 invalid_grant, sans révoquer.
- Un code d'autorisation rejoué après succès : 400 invalid_grant ; sa famille est révoquée.
- POST /revoke, token et client_id (« public ») : 200 {} que le jeton existe ou non. Un client ne révoque que ses jetons. Un refresh_token révoque sa famille ; un jeton d'accès, lui seul.
- /introspect tient compte de tout cela tout de suite. Les entrées périmées sont supprimées à chaque création.

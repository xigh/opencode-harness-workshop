# L'authentification : trois programmes, trois rôles

1. autorisation.py, le serveur d'autorisation (http://127.0.0.1:8940) : le seul à connaître les comptes et les mots de passe. Il délivre les jetons.
2. serveur_auth.py, le serveur MCP (http://127.0.0.1:8930/mcp) : il ne voit jamais un mot de passe. À chaque requête, il demande au premier si le jeton est bon.
3. client_auth.py, le client : il ne voit jamais un mot de passe non plus. Il ouvre le navigateur de la personne, puis reçoit un jeton.

Réponses en JSON UTF-8 avec Cache-Control: no-store, sauf les pages HTML. Les corps des POST du serveur d'autorisation sont en application/x-www-form-urlencoded, 20 Ko au plus. Un paramètre présent deux fois : erreur 400 invalid_request. Sur 127.0.0.1 seulement ; ailleurs, HTTPS par un reverse proxy.

## Découverte
- Sans jeton, le serveur MCP répond 401 avec : WWW-Authenticate: Bearer resource_metadata="http://127.0.0.1:8930/.well-known/oauth-protected-resource/mcp", scope="docs:lire docs:chercher"
- GET de cette adresse, sans jeton : {"resource":"http://127.0.0.1:8930/mcp","authorization_servers":["http://127.0.0.1:8940"],"scopes_supported":["docs:lire","docs:chercher"],"bearer_methods_supported":["header"]}
- GET http://127.0.0.1:8940/.well-known/oauth-authorization-server : issuer (http://127.0.0.1:8940), authorization_endpoint (/authorize), token_endpoint (/token), introspection_endpoint (/introspect), revocation_endpoint (/revoke), ces cinq adresses étant absolues ; response_types_supported ["code"], grant_types_supported ["authorization_code","refresh_token","client_credentials"], code_challenge_methods_supported ["S256"], token_endpoint_auth_methods_supported ["none","client_secret_basic"], scopes_supported ["docs:lire","docs:chercher"], authorization_response_iss_parameter_supported true.

## Une personne : code et PKCE
1. Le client tire au hasard state et code_verifier (43 caractères, base64url sans « = »). code_challenge = base64url(SHA-256(code_verifier)) sans « = ».
2. Navigateur : GET /authorize?response_type=code&client_id=…&redirect_uri=…&code_challenge=…&code_challenge_method=S256&state=…&scope=…&resource=http://127.0.0.1:8930/mcp
   Le serveur vérifie d'abord client_id et redirect_uri (égalité exacte avec clients.json). Faux : page 400, jamais de redirection. Autre défaut : 302 vers redirect_uri avec error (invalid_request, unsupported_response_type, invalid_scope, invalid_target), state et iss. scope absent : toutes les portées du client.
3. La page montre le client, l'hôte de retour, les portées ; elle demande compte et mot de passe, avec « Autoriser » et « Refuser ». Le POST /authorize reporte tous les paramètres, vérifiés de nouveau. Refus : 302 avec error=access_denied. Mauvais mot de passe : la page revient, 401, même message et même durée que le compte existe ou non.
4. Accord : 302 vers redirect_uri?code=…&state=…&iss=http://127.0.0.1:8940. Le code vit 60 secondes et sert une seule fois.
5. POST /token : grant_type=authorization_code, code, redirect_uri, client_id, code_verifier, resource. Client, redirect_uri, resource et PKCE doivent correspondre, sinon 400 invalid_grant. Réponse : {"access_token":"…","token_type":"Bearer","expires_in":300,"refresh_token":"…","scope":"…"}. Un code rejoué est refusé, les jetons déjà tirés de ce code sont révoqués.
6. POST /token : grant_type=refresh_token, refresh_token, client_id, resource : nouveau jeton d'accès, nouveau refresh_token (8 heures), l'ancien ne sert plus. Un ancien refresh_token rejoué révoque toute la famille : jetons d'accès et refresh_token. Un scope demandé ne peut que se réduire.

## Un programme sans personne : compte de service
POST /token avec Authorization: Basic base64(client_id:secret), grant_type=client_credentials, resource, scope : jeton d'accès seul, sans refresh_token. sub est le client_id. Mauvais secret : 401 invalid_client avec WWW-Authenticate: Basic.

## Vérifier et révoquer
- POST /introspect, Basic de serveur-mcp seulement, token=… : {"active":true,"iss":"http://127.0.0.1:8940","aud":"http://127.0.0.1:8930/mcp","sub":"alice","client_id":"…","groupes":["infra"],"scope":"docs:lire","exp":…}, ou {"active":false} seul.
- POST /revoke, token et client_id : 200, corps {}, que le jeton existe ou non. Un client ne révoque que ses jetons. Révoquer un refresh_token révoque sa famille.

## Le serveur MCP
- Il garde tout de PROTOCOLE.md (Origin, taille, méthodes), sauf le jeton fixe.
- Jeton absent, faux, expiré, révoqué, aud ou iss différents : 401, l'en-tête ci-dessus, avec error="invalid_token" quand un jeton est présent. Jeton dans l'adresse : refusé. Serveur d'autorisation injoignable : 503, jamais de passage.
- Portées : initialize, ping, tools/list demandent docs:lire ; lister_documents et lire_document, docs:lire ; chercher, docs:chercher. Portée manquante : 403 avec WWW-Authenticate: Bearer error="insufficient_scope", scope="…", resource_metadata="…".
- Droits : droits.json donne pour chaque document les groupes qui le voient. Document absent de droits.json : personne. Les trois outils ne montrent que ce que la personne a le droit de voir ; un document interdit répond exactement comme un document qui n'existe pas.
- Journal : date, sub, client_id, outil, résultat. Ni jeton, ni mot de passe, ni contenu.

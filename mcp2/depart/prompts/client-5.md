Lis client.py. Ajoute les protections d'adresse et de jeton.

- Redirections refusées (301, 302, 307, 308) : ErreurProtocole ; le jeton ne part vers aucune autre adresse. Utilise un opener à part, dont redirect_request rend None, sans proxy (ProxyHandler({})).
- MCP_URL en http:// seulement vers 127.0.0.1 ou localhost ; ailleurs https://. Sinon ErreurProtocole avant tout envoi. Cette vérification se fait dans connecter(), là où main() rattrape déjà les erreurs : jamais de trace Python.
- Le jeton n'est jamais affiché, même s'il est recopié par le serveur dans un message d'erreur ou dans un résultat : il est remplacé par « *** » sur stdout et stderr.

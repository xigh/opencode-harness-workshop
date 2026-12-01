# Le protocole MCP à suivre (version 2025-11-25, transport HTTP, réponses JSON)

Un seul point d'entrée : POST /mcp. Le corps est un objet JSON-RPC 2.0 en UTF-8. GET /mcp : 405. Autre chemin : 404.

Requête : {"jsonrpc":"2.0","id":1,"method":"…","params":{…}}  Réponse : {"jsonrpc":"2.0","id":1,"result":{…}} ou {"jsonrpc":"2.0","id":1,"error":{"code":-32601,"message":"…"}}. HTTP 200 dans les deux cas, Content-Type: application/json.
Notification : pas de champ « id ». Réponse : HTTP 202, corps vide.

Ordre des échanges
1. Le client envoie « initialize », params : {"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"…","version":"…"}}.
   Résultat : {"protocolVersion":"2025-11-25","capabilities":{"tools":{}},"serverInfo":{"name":"…","version":"…"}}. Le serveur répond toujours "2025-11-25", quelle que soit la version demandée.
2. Le client envoie la notification « notifications/initialized ».
3. « tools/list » : {"tools":[{"name":"…","description":"…","inputSchema":{"type":"object","properties":{…},"required":[…],"additionalProperties":false}}]}
4. « tools/call », params {"name":"…","arguments":{…}} : {"content":[{"type":"text","text":"…"}],"isError":false}
5. « ping » : {}

Le client envoie à chaque requête : Content-Type: application/json, Accept: application/json, text/event-stream, Authorization: Bearer <jeton>. Après initialize, il ajoute MCP-Protocol-Version: 2025-11-25.

Erreurs JSON-RPC : -32700 JSON illisible (id null) ; -32600 requête invalide ; -32601 méthode inconnue ; -32602 paramètres invalides ou outil inconnu ; -32603 erreur interne, sans détail.
Une erreur dans le travail de l'outil (document introuvable) n'est pas une erreur JSON-RPC : résultat normal avec "isError": true et le message dans le texte.

Sécurité, vérifiée avant de lire la méthode : jeton absent ou faux : HTTP 401 avec l'en-tête WWW-Authenticate: Bearer. En-tête Origin présent : HTTP 403 sauf http://127.0.0.1:PORT et http://localhost:PORT. Corps de plus de 1 Mo : HTTP 413.

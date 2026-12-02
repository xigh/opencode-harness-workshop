Écris serveur.py : un serveur HTTP sur 127.0.0.1, port dans la variable PORT (défaut 8930). ThreadingHTTPServer, protocol_version = "HTTP/1.1", log_message ne fait rien.

Un seul point d'entrée, POST /mcp : le corps est un objet JSON-RPC 2.0 en UTF-8.
- GET /mcp : 405. Tout autre chemin : 404. Corps vide, Content-Length: 0.
- Requête (champ « id » présent) : HTTP 200, Content-Type: application/json, {"jsonrpc":"2.0","id":…,"result":…} ou {"jsonrpc":"2.0","id":…,"error":{"code":…,"message":"…"}}. L'id rendu est celui reçu, chaîne ou nombre.
- Notification (pas de champ « id ») : HTTP 202, corps vide, quelle que soit la méthode.
- Méthode ping : result {}.
- Erreurs : JSON ou UTF-8 illisible : -32700 avec id null ; corps qui n'est pas un objet, « jsonrpc » différent de "2.0" ou « method » qui n'est pas une chaîne : -32600 ; « params » présent qui n'est pas un objet : -32602 ; méthode inconnue : -32601 ; exception imprévue : -32603, sans détail dans la réponse ; si la variable MCP_TRACE vaut 1, la trace complète (traceback.print_exc()) va sur stderr, sinon rien.

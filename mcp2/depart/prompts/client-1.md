Écris client.py : un client MCP en ligne de commande, avec urllib.request. Adresse dans MCP_URL (défaut http://127.0.0.1:8930/mcp), jeton dans MCP_JETON (facultatif).

- Une classe ClientMCP(url, jeton) avec connecter() et outils(). Trois exceptions : ErreurAcces, ErreurProtocole, ErreurOutil.
- Chaque requête est un POST, un objet JSON-RPC 2.0 en UTF-8, un « id » entier qui augmente. En-têtes : Content-Type: application/json, Accept: application/json, text/event-stream, Authorization: Bearer <jeton> si le jeton existe.
- connecter() envoie initialize, params {"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"client-mcp","version":"1"}}, puis la notification notifications/initialized (sans id, réponse 202). Toute requête après initialize, la notification comprise, porte MCP-Protocol-Version: 2025-11-25.
- outils() envoie tools/list et rend la liste.
- python3 client.py outils : connecter, puis une ligne par outil, « nom : description ». Code de sortie 0.

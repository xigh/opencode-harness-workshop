Lis client.py. Le serveur peut mal répondre. Vérifie chaque réponse.

- HTTP 401 ou 403 : ErreurAcces. Autre statut que 200 (ou 202 pour une notification) : ErreurProtocole. Serveur injoignable : ErreurProtocole.
- JSON illisible, réponse qui n'est pas un objet, « jsonrpc » différent de "2.0", « id » différent de celui de la requête, ni result ni error, result de tools/call qui n'est pas un objet : ErreurProtocole.
- « error » présent : ErreurProtocole avec son code et son message.
- connecter() refuse une autre version que 2025-11-25 : ErreurProtocole ; il n'envoie alors ni initialized ni rien d'autre.
- Content-Type absent ou inconnu : ErreurProtocole.
- Tout message affiché sur stderr tient sur une seule ligne : chaque caractère de contrôle devient une espace, 300 caractères au plus.

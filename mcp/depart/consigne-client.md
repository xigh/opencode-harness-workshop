Écris client.py : un client MCP en Python 3, bibliothèque standard seulement, qui suit exactement PROTOCOLE.md (lis-le d'abord). Il doit marcher avec serveur.py, mais aussi avec tout autre serveur conforme : ne dépends pas du code de serveur.py.

- Adresse dans MCP_URL (défaut http://127.0.0.1:8930/mcp), jeton dans MCP_JETON. Le jeton n'est jamais affiché, même dans une erreur.
- Une classe ClientMCP(url, jeton) avec connecter(), outils() et appeler(nom, arguments) qui rend le texte. connecter() vérifie la version rendue et refuse une autre version que 2025-11-25.
- En ligne de commande : python3 client.py outils ; python3 client.py appeler lire_document '{"nom":"vpn"}'.
- Une réponse peut arriver en application/json ou en text/event-stream (lignes « data: … », une ligne vide termine un événement) : accepter les deux.
- L'« id » de la réponse doit être celui de la requête. Refuser les redirections : le jeton ne doit pas partir ailleurs. Réponse limitée à 1 Mo. Délai de 20 secondes.
- Trois exceptions : ErreurAcces (401, 403), ErreurProtocole (erreur JSON-RPC ou réponse mal formée), ErreurOutil (isError true). En ligne de commande, elles donnent un message d'une ligne sur stderr et le code de sortie 1.

Écris aussi essai_client.py : il démarre serveur.py, puis un petit faux serveur dans un fil pour les cas que serveur.py ne produit pas (text/event-stream, mauvais id, redirection, mauvaise version, réponse trop grosse, isError). Il affiche « ok » ou « ÉCHEC » par règle et sort avec le code 1 s'il y a un échec. Lance-le avec : python3 essai_client.py. Corrige jusqu'à ce que tout passe. Ne modifie ni PROTOCOLE.md, ni serveur.py, ni base. N'affaiblis jamais un essai pour qu'il passe.

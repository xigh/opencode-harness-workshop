Une relecture a trouvé ces défauts. Corrige-les par de petites modifications, ajoute pour chacun un essai dans essai_serveur.py ou essai_client.py, relance les deux fichiers d'essais. Ici tu peux modifier serveur.py et client.py. N'affaiblis aucun essai.

serveur.py
1. Un fichier .md qui n'est pas en UTF-8 dans le dossier fait échouer chercher pour tous les documents (-32603). Il faut l'ignorer dans chercher ; lire_document sur ce fichier rend isError true.
2. Un nom qui contient un octet nul (« vpn\u0000 ») donne -32603. Il faut isError true.
3. Un jeton non ASCII dans Authorization fait planter la requête (hmac.compare_digest refuse les chaînes non ASCII) : la connexion se coupe et une trace Python sort. Il faut 401.
4. « params » présent mais qui n'est pas un objet (une liste) doit donner -32602, pas -32600.
5. _vider_corps lit autant d'octets que le client l'annonce, sans limite : avec un Content-Length de 10 Go, un fil reste bloqué. Lire 2 Mo au plus, avec un délai de 5 secondes, puis fermer la connexion.

client.py
6. La notification notifications/initialized doit déjà porter MCP-Protocol-Version: 2025-11-25.
7. Dans un flux text/event-stream, une notification ou un message sans le bon id peut arriver avant la réponse : il faut l'ignorer et continuer à lire. Un événement peut avoir plusieurs lignes « data: » (à joindre par un saut de ligne) et des lignes de commentaire qui commencent par « : ».
8. Un message d'erreur du serveur qui contient des retours à la ligne s'affiche sur plusieurs lignes : le message sur stderr doit tenir sur une ligne, caractères de contrôle remplacés par une espace.

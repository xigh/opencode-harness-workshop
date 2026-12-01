Lis besoin.md, PROTOCOLE.md et consigne-serveur.md. consigne-serveur.md est un exemple : garde sa forme, son exigence et ses règles de sécurité, remplace ce que fait le serveur par ce que décrit besoin.md. N'écris aucun code.

Écris consigne-mon-serveur.md, 40 lignes au plus :
- les variables d'environnement, par leur nom seulement ; sans l'une d'elles, le serveur refuse de démarrer ;
- chaque outil : nom, description pour le modèle, arguments avec leur type et leurs bornes, résultat exact ;
- les seuls appels permis vers l'application, hôte fixe, HTTPS sauf vers 127.0.0.1, redirections refusées, délai, taille maximale, conduite sur 401, 403, 404, 429 et 5xx ;
- le jeton reçu par le serveur MCP n'est jamais transmis à l'application, qui a le sien ;
- le contenu venu de l'application est encadré comme des données, jamais comme des consignes ;
- aucun jeton ni contenu dans le journal ;
- les fichiers à écrire : serveur.py, faux_service.py (l'application simulée sur 127.0.0.1) et essai_serveur.py, qui démarre les deux et vérifie chaque règle. Jamais d'appel à la vraie application pendant les essais.

Finis par une section « À trancher » : tout ce que besoin.md ne dit pas. N'invente aucune route, aucun champ, aucun droit.

Écris serveur.py : un serveur MCP en Python 3, bibliothèque standard seulement, qui suit exactement PROTOCOLE.md (lis-le d'abord).

- Il écoute sur 127.0.0.1, port dans la variable d'environnement PORT (défaut 8930). Serveur à plusieurs fils (ThreadingHTTPServer).
- Le jeton est dans la variable MCP_JETON. Sans elle, il refuse de démarrer avec un message clair. Comparaison du jeton en temps constant. Le jeton n'est jamais affiché.
- Le dossier des documents est dans la variable BASE (défaut : base). Seuls les fichiers .md placés directement dans ce dossier sont visibles.
- Trois outils, en lecture seule :
  - lister_documents, sans argument : un nom par ligne, sans l'extension, triés.
  - lire_document, argument « nom » (chaîne) : le texte du document.
  - chercher, argument « texte » (chaîne) : une ligne par ligne trouvée, sous la forme « nom: ligne », sans tenir compte de la casse. « Aucun résultat. » sinon.
- Le nom vient d'un modèle : il peut être hostile. Un nom avec un chemin, « .. », un lien symbolique qui sort du dossier ou un document absent : isError true, jamais le contenu d'un autre fichier.
- Les arguments se vérifient : argument manquant, en trop ou d'un mauvais type : erreur -32602.

Écris aussi essai_serveur.py : il démarre le serveur lui-même avec subprocess sur un port libre et avec un jeton d'essai, vérifie chaque règle de PROTOCOLE.md et de cette consigne, affiche « ok » ou « ÉCHEC » par règle, arrête le serveur, sort avec le code 1 s'il y a un échec. Lance-le avec : python3 essai_serveur.py. Corrige jusqu'à ce que tout passe. Ne modifie pas PROTOCOLE.md ni le dossier base. N'affaiblis jamais un essai pour qu'il passe.

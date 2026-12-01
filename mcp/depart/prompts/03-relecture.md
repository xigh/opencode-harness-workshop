Tu relis un travail que tu n'as pas fait. Ne modifie aucun fichier existant. Lis PROTOCOLE.md, consigne-serveur.md, consigne-client.md, serveur.py et client.py.

Cherche les écarts avec les consignes et les cas qui font planter, bloquer ou fuir un contenu. Regarde au moins : jeton absent, faux ou non ASCII ; nom avec « .. », chemin absolu, octet nul ou lien symbolique ; document qui n'est pas en UTF-8 ; « params » ou « arguments » du mauvais type ; Content-Length absent, faux ou énorme ; id de réponse différent ; flux text/event-stream avec plusieurs lignes « data: » ou un message d'un autre id ; redirection ; texte d'erreur sur plusieurs lignes ; version du protocole dans chaque en-tête.

Vérifie chaque défaut par un petit programme Python que tu lances dans ce dossier, dans un fichier relecture_*.py. Un défaut que tu n'as pas reproduit ne compte pas.

Écris corrections.md : une liste numérotée, les défauts du serveur puis ceux du client. Pour chacun, ce qu'on envoie, ce qu'on obtient, ce qu'il faut obtenir. Des mots, pas de code. Si tu ne trouves rien, écris « Aucun défaut reproduit. ».

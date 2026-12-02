Lis client.py. Ajoute-lui l'appel d'un outil.

- appeler(nom, arguments) envoie tools/call, params {"name":…,"arguments":…}. Elle rend les textes de « content » joints par un saut de ligne (les éléments d'un autre type sont ignorés).
- "isError": true : ErreurOutil avec ce texte.
- python3 client.py appeler lire_document '{"nom":"vpn"}' : affiche le texte, code 0. Arguments absents : {}. Arguments qui ne sont pas un objet JSON : message d'une ligne sur stderr, code 1, rien n'est envoyé au serveur.
- ErreurOutil, ErreurProtocole, ErreurAcces : message sur stderr, rien sur stdout, code 1, jamais de trace Python. Commande inconnue ou absente : une ligne d'usage sur stderr, code 1.

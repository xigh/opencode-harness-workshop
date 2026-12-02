Lis serveur_auth.py. Ajoute le journal.

- Une ligne JSON sur stderr par tools/call arrivé jusqu'à un outil : {"date":"AAAA-MM-JJTHH:MM:SS","sub":"…","client_id":"…","outil":"…","resultat":"ok"} ; resultat vaut « erreur » si isError est vrai ou si les arguments sont refusés.
- Une ligne aussi pour une portée refusée : resultat « portee ».
- Jamais de jeton, d'argument ni de contenu dans le journal. client_id absent de l'introspection : null.
- Un sub qui contient un saut de ligne ne produit pas une seconde ligne : json.dumps suffit. Écriture sous un verrou, avec flush.
- Rien d'autre sur stderr en marche normale : aucune trace Python, même si le client coupe la connexion.

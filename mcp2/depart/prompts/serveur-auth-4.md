Lis serveur_auth.py et droits.json. Ajoute les droits par document.

- Le chemin du fichier des droits est dans la variable d'environnement DROITS ; absente, droits.json dans le dossier courant (pas dans BASE). Contenu : {"vpn":["tous"],"sauvegardes":["infra"]}. Un document est visible si l'un des groupes de la personne (champ groupes de l'introspection) est dans sa liste. Document absent de droits.json : invisible pour tous.
- Le fichier est relu à chaque appel d'outil. Absent, illisible, ou qui n'est pas un objet de listes de chaînes : personne ne voit rien, sans erreur -32603.
- Une fonction visibles(groupes) ; les trois outils passent par elle. lister_documents et chercher ne montrent que les documents visibles. lire_document d'un document interdit répond exactement comme pour un document absent : isError true, « Document introuvable. ».
- La liste ne dit rien de plus : pas de nombre de documents cachés, pas de message différent.

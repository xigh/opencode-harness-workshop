Écris autorisation.py : pour l'instant, seulement la gestion des comptes en ligne de commande. Le serveur viendra ensuite.

- python3 autorisation.py creer-compte alice infra,tous : mot de passe demandé deux fois avec getpass ; si l'entrée standard n'est pas un terminal, lu sur sa première ligne. Nom : 1 à 32 caractères parmi a-z 0-9 . _ -. Mot de passe : 12 à 1000 caractères. Compte existant, nom ou mot de passe refusé : une ligne sur stderr, code 1, fichier inchangé.
- python3 autorisation.py desactiver-compte alice : actif passe à false. Compte inconnu : une ligne sur stderr, code 1.
- Fichier des comptes : variable COMPTES (défaut comptes.json), {"alice":{"groupes":["infra","tous"],"sel":"hex","condensat":"hex","actif":true}}. condensat = hashlib.scrypt(mot de passe en UTF-8, salt=sel, n=2**14, r=8, p=1, maxmem=64*1024*1024, dklen=32), sel de 16 octets au hasard. Écriture dans un fichier temporaire du même dossier, droits 600, puis os.replace. Fichier illisible : code 1, jamais remplacé.
- Le mot de passe n'est ni écrit ni affiché. Ces commandes ne demandent aucune autre variable.
- Une fonction verifier(nom, mot_de_passe) : True si le compte existe, est actif et que le condensat correspond (hmac.compare_digest) ; compte inconnu : calculer quand même un scrypt. Une fonction groupes(nom) : la liste, ou None si le compte est absent ou inactif. Les deux relisent le fichier.

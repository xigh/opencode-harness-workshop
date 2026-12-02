Lis client.py. Borne la lecture des réponses, en JSON comme en flux, par une seule fonction qui lit un bloc.

- Au départ de chaque requête : fin = time.monotonic() + MCP_DELAI (secondes, variable d'environnement, défaut 20). Ouvrir avec timeout = MCP_DELAI.
- lire_bloc(reponse) : reste = fin - time.monotonic() ; reste <= 0 : ErreurProtocole « Délai dépassé. ». Sinon reponse.fp.raw._sock.settimeout(reste) (ignorer AttributeError), puis reponse.read1(65536), qui rend ce qui est déjà arrivé sans attendre la suite. OSError, ValueError ou http.client.HTTPException : ErreurProtocole. Ajouter la taille lue ; plus de 1 000 000 octets en tout : ErreurProtocole.
- JSON : appeler lire_bloc jusqu'à un bloc vide. Flux : garder les octets dans un tampon, appeler lire_bloc quand il n'y a plus de ligne entière dedans. N'utilise plus ni read() ni readline() ni l'itération sur la réponse.
- Ainsi un serveur qui envoie une ligne par seconde ne contourne pas le délai total, une seule ligne énorme ne remplit pas la mémoire, la réponse trouvée dans un flux est rendue tout de suite : fermer la réponse sans lire la suite.

Lis autorisation.py. Ajoute les défenses.

- Cinq échecs de suite sur un nom de compte : ce nom est refusé pendant 60 secondes, même avec le bon mot de passe, avec la même page 401. Un succès remet à zéro. 1000 noms gardés au plus.
- Content-Length absent, négatif ou illisible : 400. Corps de plus de 20 000 octets : 413, Connection: close, sans lire le corps. Corps qui n'est pas en UTF-8 : 400. Un paramètre présent deux fois dans un POST : 400 {"error":"invalid_request"}.
- Une coupure du client ne fait pas sortir de trace Python.
- Authorization Basic avec des caractères non ASCII ou un base64 faux : 401 invalid_client, jamais 500.
- Deux échanges simultanés du même code, ou du même refresh_token : un seul réussit (lecture et écriture sous le même verrou).
- Aucun secret, mot de passe, code ni jeton sur stdout ou stderr.

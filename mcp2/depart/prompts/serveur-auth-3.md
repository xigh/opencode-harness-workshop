Lis serveur_auth.py. Ajoute les portées. Le champ scope de l'introspection est une liste séparée par des espaces.

- tools/call de l'outil chercher demande docs:chercher. Tout le reste, notifications comprises, demande docs:lire.
- Portée manquante : 403, corps vide, en-tête WWW-Authenticate exactement : Bearer error="insufficient_scope", scope="LA PORTÉE MANQUANTE", resource_metadata="ORIGINE/.well-known/oauth-protected-resource/mcp". L'outil n'est pas exécuté.
- docs:chercher ne donne pas docs:lire. « docs:lire2 » n'est pas docs:lire.
- La portée se vérifie après le JSON : un JSON illisible reste -32700.

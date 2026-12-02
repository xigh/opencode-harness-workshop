Lis client.py. La réponse à une requête peut aussi arriver en Content-Type: text/event-stream. Accepte les deux formes.

- Lignes terminées par \n ou \r\n. « data: … » : donnée (une espace après les deux-points est facultative). Plusieurs lignes « data » dans un même événement se joignent par un saut de ligne. Une ligne vide termine l'événement. Les lignes qui commencent par « : » et les autres champs (event, id, retry) sont ignorés.
- Dans le flux, un message sans le bon id (notification, requête, autre réponse) est ignoré et la lecture continue. Un événement dont la donnée n'est pas du JSON est ignoré.
- Dès que la réponse attendue est là, arrêter de lire sans attendre la fin du flux. Flux fini sans elle : ErreurProtocole.
- L'UTF-8 se décode par ligne entière, jamais par morceau.

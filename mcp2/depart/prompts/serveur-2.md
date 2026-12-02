Lis serveur.py. Ajoute-lui la poignée de main MCP et un premier outil.

- initialize rend toujours {"protocolVersion":"2025-11-25","capabilities":{"tools":{}},"serverInfo":{"name":"…","version":"…"}}, quelle que soit la version demandée.
- tools/list rend {"tools":[…]} ; un outil : {"name":"lister_documents","description":"…","inputSchema":{"type":"object","properties":{},"required":[],"additionalProperties":false}}.
- tools/call, params {"name":"…","arguments":{…}} : rend {"content":[{"type":"text","text":"…"}],"isError":false}. « arguments » absent vaut {}. Outil inconnu, « name » absent, « arguments » qui n'est pas un objet : -32602.
- lister_documents : les fichiers .md placés directement dans le dossier BASE (variable d'environnement, défaut base), un nom par ligne, sans l'extension, triés. Le dossier est relu à chaque appel.

Lis serveur.py. Le nom d'un document vient d'un modèle : il peut être hostile. Durcis les trois outils.

- lire_document n'accepte qu'un nom rendu par lister_documents, à l'identique. Tout le reste (« .. », chemin, chemin absolu, barre oblique, octet nul, extension, nom vide, nom très long) : isError true, « Document introuvable. », jamais -32603.
- Un lien symbolique qui mène hors de BASE, un sous-dossier, un fichier qui n'est pas en .md : invisibles pour les trois outils. Un lien symbolique qui reste dans BASE est permis.
- Un fichier .md qui n'est pas en UTF-8 : chercher l'ignore et continue avec les autres ; lire_document rend isError true, « Document introuvable. ». 
- Un fichier qui disparaît entre la liste et la lecture : isError true.

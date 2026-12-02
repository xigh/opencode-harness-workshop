Lis serveur.py. Ajoute-lui deux outils, déclarés aussi dans tools/list avec leur inputSchema (additionalProperties false).

- lire_document, argument « nom » (chaîne, obligatoire) : le texte du document, en UTF-8. Document absent : ce n'est pas une erreur JSON-RPC, c'est un résultat avec "isError": true et le texte « Document introuvable. ».
- chercher, argument « texte » (chaîne, obligatoire) : une ligne par ligne trouvée, sous la forme « nom: ligne », documents triés, sans tenir compte de la casse. « Aucun résultat. » sinon, avec isError false.
- Pour les trois outils, les arguments se vérifient : argument manquant, en trop ou d'un mauvais type : erreur -32602.

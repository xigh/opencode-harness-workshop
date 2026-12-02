#!/usr/bin/env python3
"""Note un programme, sans aucun modèle. Écrit par Claude.

  verifier.py PROGRAMME ETAPE DOSSIER      PROGRAMME : serveur client autorisation serveur-auth client-auth ensemble

L'étape N rejoue aussi les étapes 1 à N-1. Écrit DOSSIER/rapport.md (les échecs, pour OpenCode) et ajoute une ligne à mesures.csv, à côté du DOSSIER.
Code de sortie : 0 si tout passe, 1 sinon, 2 si l'appel est faux."""
import csv, importlib, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
for f in (sys.stdout, sys.stderr): f.reconfigure(encoding='utf-8', errors='replace')
from commun import Bilan, Prog
PROGS = ['serveur', 'client', 'autorisation', 'serveur-auth', 'client-auth', 'ensemble']


def noter(prog, n, D):
    V = importlib.import_module('v_' + prog.replace('-', '_')); B = Bilan(); t0 = time.time(); D = os.path.abspath(D); B.etape = 1
    if not os.path.exists(os.path.join(D, V.FICHIER)): B.v(V.FICHIER + ' existe', False, V.FICHIER, 'absent')
    else:
        try: V.verifier(D, n, B)
        except Exception: B.v('le vérificateur a pu finir', False, 'une réponse exploitable', traceback.format_exc()[-400:])
    faits = {e for e, *_ in B.lignes}
    for e in range(1, n + 1):
        if e not in faits: B.etape = e; B.v(f'étape {e} mesurée', False, 'les étapes précédentes démarrent', 'non mesurée')
    ok, tot = sum(l[2] for l in B.lignes), len(B.lignes); ici = [l for l in B.lignes if l[0] == n]; d = time.time() - t0
    mauvais = [l for l in B.lignes if not l[2]]
    with open(os.path.join(D, 'rapport.md'), 'w', encoding='utf-8') as f:
        f.write(f'# Rapport : {V.FICHIER}, étape {n} (prompts/{prog}-{n}.md)\n\n{ok} contrôles réussis sur {tot}.\n' + ''.join(f'\n## ÉCHEC, étape {e} (prompts/{prog}-{e}.md) : {nom}\n- dernière requête envoyée : {env}\n- attendu : {a}\n- reçu : {r}\n' for e, nom, o, a, r, env in mauvais[:8]) + (f'\n{len(mauvais) - 8} autres échecs ne sont pas détaillés : corriger d’abord ceux-ci, ils ont souvent la même cause.\n' if len(mauvais) > 8 else ''))
        tr = [t for t in (x.traces() for x in Prog.tous) if t]
        if ok < tot and tr: f.write('\n## Traces Python du programme pendant la mesure\n```\n' + '\n'.join(tr)[:3000] + '\n```\n')
    fich = os.path.join(os.path.dirname(D), 'mesures.csv'); neuf = not os.path.exists(fich)
    with open(fich, 'a', newline='', encoding='utf-8') as f:
        w = csv.writer(f); neuf and w.writerow(['date', 'dossier', 'programme', 'etape', 'reussis_etape', 'total_etape', 'reussis_cumul', 'total_cumul', 'sautes', 'duree_s']); w.writerow([time.strftime('%Y-%m-%dT%H:%M:%S'), os.path.basename(D), prog, n, sum(l[2] for l in ici), len(ici), ok, tot, B.sautes, round(d, 1)])
    print(f'\n{prog}, étape {n} : {sum(l[2] for l in ici)}/{len(ici)} sur l’étape, {ok}/{tot} au total' + (f', {B.sautes} sautés' if B.sautes else '') + f' ({d:.0f} s)'); return ok == tot


if __name__ == '__main__':
    try: prog, n, D = sys.argv[1], int(sys.argv[2]), sys.argv[3]; V = importlib.import_module('v_' + prog.replace('-', '_')) if prog in PROGS else None; assert V and 1 <= n <= V.ETAPES and os.path.isdir(D)
    except (IndexError, ValueError, AssertionError): print(__doc__); sys.exit(2)
    sys.exit(0 if noter(prog, n, D) else 1)

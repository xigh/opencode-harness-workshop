#!/usr/bin/env python3
"""Joue les étapes d'un programme avec OpenCode et note chacune. Écrit par Claude.

  jouer.py DOSSIER PROGRAMME [PREMIERE] [DERNIERE]

À chaque étape : une session neuve d'OpenCode, puis verifier.py ; s'il reste des échecs, une session neuve avec prompts/corriger.md, tant que la note monte ; une correction qui fait baisser la note est annulée ; arrêt après ESSAIS corrections de suite sans progrès, dix en tout. S'arrête à la première étape qui ne passe pas.
Variables : OPENCODE (la commande, défaut : opencode), ESSAIS (défaut 3), REPRENDRE=1 (la première étape est déjà écrite : commencer par la noter), DELAI (secondes par session, défaut 900). Tout est gardé dans DOSSIER-journal/."""
import os, re, shutil, subprocess, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); PROGS = {'serveur': 5, 'client': 6, 'autorisation': 6, 'serveur-auth': 5, 'client-auth': 5}
for f in (sys.stdout, sys.stderr): f.reconfigure(encoding='utf-8', errors='replace')
try: D, prog = os.path.abspath(sys.argv[1]), sys.argv[2]; a = int(sys.argv[3]) if len(sys.argv) > 3 else 1; z = int(sys.argv[4]) if len(sys.argv) > 4 else PROGS[prog]
except (IndexError, KeyError, ValueError): sys.exit(__doc__)
JR = D + '-journal'; os.makedirs(JR, exist_ok=True); OC = (os.environ.get('OPENCODE') or shutil.which('opencode') or 'opencode').split('|'); fichier = prog.replace('-', '_') + '.py'


def opencode(texte, nom):
    t = time.time()
    with open(os.path.join(JR, nom + '.jsonl'), 'wb') as o, open(os.path.join(JR, nom + '.err'), 'wb') as e:
        try: c = subprocess.run([*OC, 'run', '--standalone', '--format', 'json', texte], cwd=D, stdin=subprocess.DEVNULL, stdout=o, stderr=e, timeout=float(os.environ.get('DELAI', 900))).returncode
        except subprocess.TimeoutExpired: c = 'délai'
    print(f'{time.strftime("%H:%M:%S")} OpenCode {nom} : {time.time() - t:.0f} s, code {c}', flush=True)


def note(n, nom):
    r = subprocess.run([sys.executable, os.path.join(ICI, 'verifier', 'verifier.py'), prog, str(n), D], capture_output=True, text=True, encoding='utf-8', errors='replace')
    open(os.path.join(JR, nom + '.note'), 'w', encoding='utf-8').write(r.stdout + r.stderr); print('         ' + (r.stdout.strip().splitlines() or ['?'])[-1], flush=True)
    if os.path.exists(os.path.join(D, fichier)): shutil.copy(os.path.join(D, fichier), os.path.join(JR, nom + '.py'))
    d = re.search(r'(\d+)/(\d+) au total', r.stdout); return r.returncode == 0, int(d[1]) if d else 0


for n in range(a, z + 1):
    nom = f'{prog}-{n}'
    if n == a and os.environ.get('REPRENDRE'): nom += '-reprise'
    else: opencode(f"Lis prompts/{nom}.md, puis fais exactement ce qu'il demande.", nom)
    ok, m = note(n, nom); k = sans = 0; meilleur = nom
    while not ok and k < 10 and sans < int(os.environ.get('ESSAIS', 3)):
        k += 1; opencode('Lis prompts/corriger.md, puis fais exactement ce qu\'il demande.', f'{nom}-correction{k}'); ok, m2 = note(n, f'{nom}-correction{k}'); sans = 0 if m2 > m else sans + 1
        if m2 < m: shutil.copy(os.path.join(JR, meilleur + '.py'), os.path.join(D, fichier)); print(f'         {m2} < {m} : correction annulée, retour à {meilleur}', flush=True)
        elif m2 > m: meilleur = f'{nom}-correction{k}'
        m = max(m, m2)
    if not ok: print(f'{nom} : arrêt, il reste des échecs (rapport.md)'); sys.exit(1)
print(f'{prog} : terminé')

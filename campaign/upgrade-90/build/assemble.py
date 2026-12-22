"""python3 assemble.py   Puts guides and records into their folders next to the day folders, and writes the file index."""
import glob, os, shutil, render
O, H = render.OUT, render.HERE + '/..'
MAP = {'Brand-Guidelines': ['docs/01*'], 'Research': ['docs/03*'], 'Content-Audit': ['docs/02*', 'docs/14*', 'docs/before-after/*', 'records/audit_90*'], 'Captions': ['docs/04*'], 'Hashtags': ['docs/05*'], 'Threads': ['docs/12*'], 'Product-Promotion': ['docs/06*'], 'Instagram-Profile': ['docs/07*'], 'Growth-Plan': ['docs/08*'], 'Analytics': ['docs/09*'], 'Publishing-Guide': ['docs/10*', 'docs/11*'], 'Licenses': ['docs/13*', 'records/art_licences.csv'], 'Content-Calendar': ['records/calendar.csv'], '.': ['docs/README.md', 'docs/PROGRESS.md']}
for d, ps in MAP.items():
    os.makedirs(f'{O}/{d}', exist_ok=True)
    for p in ps:
        fs = glob.glob(f'{H}/{p}'); assert fs, p
        for f in fs: shutil.copy(f, f'{O}/{d}/')
os.makedirs(O + '/Original-Content', exist_ok=True)
open(O + '/Original-Content/README.md', 'w').write('# The 90 earlier posts\n\nThey were not changed or deleted.\n\n- Texts and builder: `campaign/artist-plan/` on the main branch\n- Pictures: branch `media/artist-plan`, and the project folder `artist-plan`\n- Scores: `Content-Audit`\n')
L = ['# File index\n', '| Folder | Files | Size |', '|---|---|---|']; n = s = 0
for d in sorted(x for x in glob.glob(O + '/*') + glob.glob(O + '/20*/Week*/*') if os.path.isdir(x) and not os.path.basename(x).startswith('20')):
    fs = [os.path.join(a, f) for a, _, c in os.walk(d) for f in c]; z = sum(map(os.path.getsize, fs)); n += len(fs); s += z
    L.append(f"| `{os.path.relpath(d, O)}` | {len(fs)} | {z/1e6:.1f} MB |")
L.append(f'\nTogether: {n} files, {s/1e9:.2f} GB, plus README, PROGRESS and this index.\n'); open(O + '/FILE-INDEX.md', 'w').write('\n'.join(L)); print(n, s / 1e9)

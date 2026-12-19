import sys,pandas as pd
from pathlib import Path
from bokeh.document import Document
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import creer_application
x=pd.read_csv(ROOT / 'donnees_projet_avec_groupes.csv',keep_default_na=False,na_values=[''])
a,d=creer_application(x,diagnostic=True)
assert len(d['cadres'])==8
assert len(d['selection']())==1085
for name,f in d['liaisons']: print('default',name,type(f()).__name__)
doc=Document(); a.server_doc(doc); print('Bokeh document roots',len(doc.roots)); assert len(doc.roots)>0
# Build independent session and exercise filters, incompatible state and export.
b,e=creer_application(x,diagnostic=True)
e['annee_carte'].value=2022
e['continent'].value='Europe'
assert e['annee_carte'].value==2022
assert e['selection']().continent.eq('Europe').all()
assert d['continent'].value=='Tous'
for name,f in e['liaisons']: print('Europe',name,type(f()).__name__)
e['pays'].value=['Canada']
assert e['selection']().empty
for name,f in e['liaisons']: print('empty',name,type(f()).__name__)
e['reset'](None)
assert len(e['selection']())==1085
e['groupe'].value=1
assert e['selection']().groupe.eq(1).all()
export=pd.read_csv(e['export'](),keep_default_na=False,na_values=[''])
assert len(export)==len(e['selection']())==405
print('Dashboard smoke tests passed')

"""Graph the trade-off observed in the historical inspection replay."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

root=Path(__file__).resolve().parent
a=json.loads((root/'shared.json').read_text())
b=json.loads((root/'targeted.json').read_text())
w=json.loads((root/'certificate.json').read_text())['proof']
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'bpi','font.family':'DejaVu Sans',
                     'text.color':'#17364c','xtick.color':'#566c7b','ytick.color':'#566c7b'})
fig=plt.figure(figsize=(11.5,5.6),facecolor='white')
ax=fig.add_axes([.087,.208,.575,.56])
fig.text(.04,.907,'Que coûte la vérification des 44 décisions ?',size=21,weight='bold')
fig.text(.04,.835,'Chaque étape ajoute 11 sélections à contrôler. Les verdicts déjà lus sont réutilisés.',size=12)
ax.spines[:].set_visible(False)
ax.set_xlim(10,45)
ax.set_ylim(0,3400)
ax.set_xticks([11,22,33,44])
ax.set_yticks([0,1000,2000,3000])
fmt=lambda n:f'{int(n):,}'.replace(',',' ')
ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:fmt(v)))
ax.tick_params(length=0,pad=6,labelsize=10)
ax.grid(axis='y',color='#E1E9EC',lw=1,zorder=0)
ax.set_xlabel('Nombre de décisions tranchées',size=11,labelpad=9)
fig.text(.075,.758,'Verdicts consultés',size=10,color='#526c7a')
lines=[
    ('Rang croissant',b['forward']['totals'],'#818498',0),
    ('Rang décroissant',b['reverse']['totals'],'#906335',50),
    ('Rang moyen fixe',a['static'],'#395687',-55),
    ('Avec retour des audits',a['totals'],'#00796b',100),
    ('Minimum a posteriori',[dict(grades=t['minimum']) for t in a['totals']],'#5b7181',-75)]
for i,(label,values,color,adjust) in enumerate(lines):
    ys=[v['grades'] for v in values]
    ax.plot([11,22,33,44],ys,lw=3.3 if i==3 else 1.8,ls='--' if i==4 else '-',
            color=color,marker='o',ms=7 if i==3 else 5,zorder=4)
    ax.text(45.25,ys[-1]+adjust,fmt(ys[-1]),va='center',color=color,size=11,weight='bold')
    ax.text(49.1,ys[-1]+adjust,label,va='center',size=10.6,color=color,
            weight='bold' if i==3 else 'normal')
fig.text(.04,.044,f"Problèmes distincts ouverts à la dernière étape     •     Avec retour des audits   {a['totals'][-1]['ids']}     •     Rang moyen fixe   {a['static'][-1]['ids']}     •     Minimum   {w['ids']}",size=10)
fig.savefig(root/'controle.svg',metadata={'Date':None})

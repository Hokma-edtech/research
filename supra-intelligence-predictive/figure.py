"""Render the French risk-versus-coverage figure from validation outputs."""
import json
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
mpl.rcParams.update({'font.size': 10, 'svg.fonttype': 'none', 'svg.hashsalt': 'bpi',
                     'font.family':'DejaVu Sans', 'text.color':'#142e44'})
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
results = json.loads((root/'dag'/'validation.json').read_text())['laws']
fig,ax = plt.subplots(figsize=(9.5,5.8))
fig.subplots_adjust(left=.1,right=.785,top=.815,bottom=.2)
fig.text(.046,.919,"Combien de réponses peut-on valider ?",fontsize=19,fontweight='bold')
fig.text(.047,.863,"Douze politiques, 128 circuits et un budget maximal de quatre unités par épisode",fontsize=11)
ax.set(xlim=(0,81),ylim=(0,37),yticks=range(0,36,5),xticks=range(0,81,10))
ax.set_xlabel("Part des questions traitées (%)",labelpad=10)
ax.set_ylabel("Erreur parmi les réponses (%)",labelpad=9)
ax.set_axisbelow(True)
ax.grid(axis='y',color='#dce5eb',lw=.75)
ax.tick_params(length=0,pad=6,colors='#36536a')
for s in ax.spines.values():
    s.set_visible(False)
ax.axhspan(0,10,color='#eff8f6',zorder=-1)
ax.axhline(10,color='#556876',ls='--',lw=1)
for name,title,color,dy in [('ordinary','Loi ordinaire','#007d71',-1.1),
                            ('shift','Bruit modifié','#2457ae',0.),
                            ('omitted','Inversion cachée','#b4492a',0.)]:
    data=results[name]
    x,y=zip(*[(v['exact']['coverage']*100,v['exact']['risk']*100) for v in data['candidates']])
    ax.plot(x,y,marker='o',ms=4,color=color,lw=2)
    ax.text(82,y[-1]+dy,title,color=color,va='center',weight='bold')
    i=data['chosen_index']
    if i is not None:
        ax.scatter([x[i]],[y[i]],s=120,facecolor='white',edgecolor=color,lw=2.5,zorder=4)
        text=('73,32 %' if name=='ordinary' else '43,25 %')
        pos=(64,3) if name=='ordinary' else (30,15)
        ax.annotate(text,(x[i],y[i]),xytext=pos,color=color,weight='bold',
                    arrowprops=dict(arrowstyle='-',color=color,shrinkB=6))
ax.text(1,10.9,'Plafond de 10 %',color='#405a6b',fontsize=9)
fig.text(.047,.052,"Les cercles blancs indiquent les choix après validation sur 65 536 épisodes par loi. Les courbes montrent",fontsize=9)
fig.text(.047,.023,"les valeurs exactes du simulateur. En cas d’inversion cachée, aucune politique ne respecte le plafond.",fontsize=9)
fig.savefig(root/'risque.svg',metadata={'Date':None})
plt.close(fig)

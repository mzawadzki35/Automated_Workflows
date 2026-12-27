"""Render the submitted map and monthly sampling counts from the published results."""
from pathlib import Path
import json
import datetime as dt
import rasterio
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

root=Path(__file__).resolve().parent
folder=root/'result'
with rasterio.open(folder/'index.tif') as src:
    data=src.read(1)
    b=src.bounds
    attempt=src.tags()['ATTEMPT_ID']
with rasterio.open(folder/'valid_mask.tif') as mask:
    valid=mask.read(1)
assert np.array_equal(valid==1,np.isfinite(data))
items=json.loads((folder/'assessments.json').read_text())
scene=next(a for a in items if a.get('attempt_id')==attempt)
assert scene['outcome']=='accepted' and scene['member_id']=='S2C_T34UDA_20250605T095638_L2A'
assert abs(np.nanmean(data)-scene['mean_ndmi'])<1e-6
counts=[len({a['member_id'].split('_')[2][:8] for a in items if a.get('outcome')=='accepted'
             and a['member_id'].split('_')[2][4:6]==f'{m:02}'}) for m in range(1,13)]
ink='#14343f'
teal='#00766c'
rust='#b94f24'
plt.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'font.size':10})
fig=plt.figure(figsize=(12,7.3),facecolor='white')
fig.text(.055,.939,'LAS WOLSKI    /    KRAKÓW                                      SENTINEL-2C    •    05 JUN 2025    •    09:56 UTC',fontsize=11,color=teal,weight='bold')
fig.text(.055,.862,'Vegetation moisture response',fontsize=25,weight='bold')
ax=fig.add_axes([.055,.165,.405,.65])
cmap=LinearSegmentedColormap.from_list('ndmi',['#93391d','#d48035','#f8e4ae','#c1dfb5','#5cac92','#08796e','#003d4a'])
cmap.set_bad('#dedfe2')
im=ax.imshow(data,extent=(b.left,b.right,b.bottom,b.top),interpolation='nearest',vmin=-.3,vmax=.6,cmap=cmap)
ax.axis('off')
ax.plot([417040,417540],[5543810]*2,color='white',lw=6)
ax.plot([417040,417540],[5543810]*2,color=ink,lw=3)
ax.text(417290,5543870,'500 m',ha='center',bbox=dict(facecolor='white',edgecolor='none',pad=1))
ax.annotate('N',xy=(418990,5545810),xytext=(418990,5545580),ha='center',color='white',weight='bold',arrowprops=dict(color='white',width=2,headwidth=8))
cb=fig.colorbar(im,cax=fig.add_axes([.07,.108,.375,.017]),orientation='horizontal',ticks=[-.3,0,.15,.3,.45,.6])
cb.outline.set_visible(False)
fig.text(.07,.04,'NDMI  ·  unitless      Gray = masked or outside the study area',fontsize=9)
fig.text(.515,.76,f"{scene['mean_ndmi']:.4f}",size=30,weight='bold',color=teal)
fig.text(.75,.76,f"{scene['valid_fraction']:.2%}",size=30,weight='bold',color=teal)
fig.text(.517,.714,'Mean NDMI')
fig.text(.752,.714,f"{scene['valid_pixels']:,} / {scene['aoi_pixels']:,} pixels")
fig.text(.517,.626,'20 m grid   /   UTM 34N   /   EPSG:32634',weight='bold')
fig.text(.517,.58,'19.840–19.870° E    •    50.040–50.060° N')
fig.text(.517,.478,'Usable observation dates in 2025',size=14,weight='bold')
a=fig.add_axes([.518,.19,.433,.237])
a.bar(range(12),counts,color=[teal if v>=3 else rust for v in counts],width=.68)
a.axhline(3,ls='--',color=ink,lw=1)
for i,v in enumerate(counts):a.text(i,v+.16,str(v),ha='center',weight='bold')
a.set(ylim=(0,8),xlim=(-.6,11.6),xticks=range(12),xticklabels=[dt.date(2025,m,1).strftime('%b') for m in range(1,13)],yticks=[])
a.tick_params(length=0,pad=6)
for spine in a.spines.values():spine.set_visible(False)
fig.text(.518,.102,'Orange months fall below three usable dates.',color=rust,weight='bold')
fig.text(.518,.058,'Each day counts once, even when two scenes pass QC.',fontsize=9)
fig.savefig(root/'las_wolski.png',dpi=150)

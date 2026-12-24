from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parent / 'assets'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})

def box(ax, xy, w, h, text, fc='#E8EEF2', ec='#455A64', fs=11):
    p=FancyBboxPatch(xy,w,h,boxstyle='round,pad=0.02,rounding_size=0.03',fc=fc,ec=ec,lw=1.4)
    ax.add_patch(p); ax.text(xy[0]+w/2,xy[1]+h/2,text,ha='center',va='center',fontsize=fs,wrap=True)

def arrow(ax,a,b):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='<->',mutation_scale=14,lw=1.2,color='#455A64'))

# Architecture
fig,ax=plt.subplots(figsize=(12,7)); ax.set_xlim(0,12); ax.set_ylim(0,7); ax.axis('off')
box(ax,(4.6,5.8),2.8,.7,'Интернет / внешняя сеть',fc='#F3E9E2')
box(ax,(4.4,4.4),3.2,.8,'ViPNet Coordinator HW1000\nVPN + межсетевой экран',fc='#E4EEE6')
box(ax,(4.5,2.9),3,.75,'D-Link DGS-1210-28/ME\nVLAN 10 / 20 / 30')
box(ax,(.5,1.0),3.2,1.0,'10 рабочих станций\nWindows 11 Pro + Secret Net Studio\nKaspersky + ПАК «Соболь»')
box(ax,(4.4,1.0),3.2,1.0,'Сервер защищённой сети\nAD DS, файловый сервер, резервные копии\nSecret Net Server + KSC')
box(ax,(8.3,1.0),3.2,1.0,'АРМ администратора ИБ\nКонсоли управления, журналы\nотдельная учётная запись')
arrow(ax,(6,5.8),(6,5.2)); arrow(ax,(6,4.4),(6,3.65))
arrow(ax,(4.5,3.15),(2.1,2)); arrow(ax,(6,2.9),(6,2)); arrow(ax,(7.5,3.15),(9.9,2))
ax.text(6,6.8,'Структурная схема защищённого ПАК',ha='center',fontsize=15,fontweight='bold')
fig.savefig(OUT/'architecture.png',dpi=180,bbox_inches='tight'); plt.close(fig)

# Data flow
fig,ax=plt.subplots(figsize=(12,6)); ax.set_xlim(0,12); ax.set_ylim(0,6); ax.axis('off')
steps=[('1. Включение ПК','ПАК «Соболь»\nконтроль целостности'),('2. Аутентификация','Идентификатор + пароль\nучётная запись домена'),('3. Проверка политики','Secret Net Studio\nроль и уровень доступа'),('4. Доступ к данным','Файловый сервер\nACL и мандатные метки'),('5. Аудит','Журналы событий\nцентральный сбор')]
for i,(t,s) in enumerate(steps):
    x=.2+i*2.35; box(ax,(x,2.4),1.95,1.55,t+'\n\n'+s,fc='#EEF3F6' if i<4 else '#E4EEE6',fs=9.5)
    if i<4: arrow(ax,(x+1.95,3.18),(x+2.32,3.18))
ax.text(6,5.3,'Последовательность обработки конфиденциальной информации',ha='center',fontsize=15,fontweight='bold')
ax.text(6,1.25,'Любое несоответствие на этапах 1–3 приводит к блокированию доступа;\nпопытка НСД фиксируется до завершения рабочей сессии.',ha='center',fontsize=11,color='#455A64')
fig.savefig(OUT/'dataflow.png',dpi=180,bbox_inches='tight'); plt.close(fig)

# Budget
labels=['Рабочие места','Сервер и СХД','Сеть и ИБП','Аппаратная защита','ПО и лицензии','Внедрение']
vals=[880,415,1202,250,1180,200]
colors=['#52796F','#6D8EA0','#84A98C','#A68A64','#7D6B91','#999999']
fig,ax=plt.subplots(figsize=(10,5.5)); bars=ax.barh(labels[::-1],vals[::-1],color=colors[::-1])
for b,v in zip(bars,vals[::-1]): ax.text(v+20,b.get_y()+b.get_height()/2,f'{v:,} тыс. ₽'.replace(',',' '),va='center',fontsize=10)
ax.set_xlabel('Ориентировочная стоимость, тыс. руб.'); ax.set_title('Распределение бюджета проекта (итого 4 127 тыс. руб.)',fontweight='bold')
ax.spines[['top','right']].set_visible(False); ax.grid(axis='x',alpha=.2); ax.set_xlim(0,1400)
fig.savefig(OUT/'budget.png',dpi=180,bbox_inches='tight'); plt.close(fig)

# Comparison
names=['Secret Net\nStudio','Dallas Lock\n8.0-K','Astra Linux\n(встроенные СЗИ)']
metrics={'Контроль доступа':[5,5,5],'Контроль носителей':[5,5,3],'Доверенная загрузка':[5,3,3],'Централизованное\nуправление':[5,5,2],'Совместимость\nс выбранной сетью':[5,4,3]}
fig,ax=plt.subplots(figsize=(11,6)); import numpy as np
x=np.arange(len(metrics)); w=.24
for i,n in enumerate(names):
    v=[metrics[k][i] for k in metrics]; bars=ax.bar(x+(i-1)*w,v,w,label=n,color=colors[i])
    for b,val in zip(bars,v): ax.text(b.get_x()+b.get_width()/2,val+.07,str(val),ha='center',fontsize=9)
ax.set_xticks(x,metrics.keys()); ax.set_ylim(0,5.8); ax.set_ylabel('Экспертная оценка, баллы'); ax.set_title('Сравнение альтернатив по критериям проекта',fontweight='bold'); ax.legend(loc='upper right'); ax.grid(axis='y',alpha=.2); ax.spines[['top','right']].set_visible(False)
fig.savefig(OUT/'comparison.png',dpi=180,bbox_inches='tight'); plt.close(fig)
print('Созданы рисунки:', OUT)

import numpy as np, matplotlib, os
# Gera as figuras dos slides a partir de dados/ (exportados por exportar_dados.m).
# Uso: python3 gerar_figuras.py   (fonte IBM Plex opcional: pasta com .ttf em PLEX_TTF)
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.font_manager as fm
T=os.environ.get('PLEX_TTF','')
if T and os.path.isdir(T):
    for f in os.listdir(T): fm.fontManager.addfont(os.path.join(T,f))
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(H,'dados')+'/'; O=os.path.join(H,'png')+'/'; os.makedirs(O,exist_ok=True)
PAPER='#F2EFE7'; INK='#0F2130'; MUTED='#5A6672'; GRID='#DCD6C8'; LBL='#008F7A'; SBL='#B86A10'; USBL='#2A5F9E'; RED='#B3261E'
def px(v): return v*0.72
plt.rcParams.update({'font.family':'IBM Plex Sans','font.size':px(22),'axes.facecolor':PAPER,'figure.facecolor':PAPER,
 'axes.edgecolor':MUTED,'axes.labelcolor':INK,'xtick.color':MUTED,'ytick.color':MUTED,'axes.linewidth':0.8,
 'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':GRID,'grid.linewidth':0.6,
 'xtick.labelsize':px(22),'ytick.labelsize':px(22),'axes.labelsize':px(24),'lines.solid_capstyle':'round',
 'xtick.major.size':0,'ytick.major.size':0,'xtick.major.pad':8,'ytick.major.pad':8})
MONO='IBM Plex Mono'
def fig(w,h): return plt.figure(figsize=(w/100,h/100))
def save(f,n): f.savefig(O+n,dpi=200,facecolor=PAPER); plt.close(f); print(n)
def lab(ax,x,y,s,**k): ax.text(x,y,s,color=k.pop('color',INK),fontsize=k.pop('fs',px(20)),**k)

# A — perfil c(z)
f=fig(576,624); ax=f.add_axes([0.19,0.10,0.74,0.86])
others=['argo_6901998_2025-07-30','argo_6901998_2025-08-09','argo_7901143_2025-07-14','argo_7901143_2025-07-24']
for o in others:
    d=np.loadtxt(D+'c_'+o+'.csv',delimiter=','); ax.plot(d[:,1],d[:,0],color='#A9B2B9',lw=1.4)
d=np.loadtxt(D+'c_argo_6901998_2025-07-20.csv',delimiter=','); z,c=d[:,0],d[:,1]
ax.axvline(1500,color=RED,lw=1.6,ls=(0,(4,3)))
ax.plot(c,z,color=INK,lw=2.6)
ax.set_ylim(2000,0); ax.set_xlim(1492,1531); ax.set_xticks([1500,1510,1520,1530]); ax.set_xlabel('c  [m/s]'); ax.set_ylabel('profundidade  [m]')
i=np.argmin(c[z<900]); lab(ax,c[i]+2.2,z[i]+30,f'mín. {c[i]:.0f} m/s',fs=px(22),va='center',ha='left')
j=np.argmax(c[(z>900)&(z<1500)]); zz=z[(z>900)&(z<1500)][j]; cc=c[(z>900)&(z<1500)][j]
lab(ax,cc+1.5,zz,'Água Mediterrânica',fs=px(22),va='center',color=MUTED)
lab(ax,1529.5,180,f'superfície {c[0]:.0f} m/s',fs=px(22),ha='right',va='top')
lab(ax,1499.2,1000,'1500 m/s',color=RED,fs=px(22),va='center',ha='right',rotation=90)
lab(ax,1512,1960,'— 6901998, 20/07/2025\n— outros 4 perfis',color=MUTED,fs=px(20),va='bottom')
save(f,'svp.png'); print('cmin',c[i],z[i],'csurf',c[0])

# B — enlace
M=np.loadtxt(D+'enlace.csv',delimiter=','); r=M[:,0]/1000
f=fig(1040,640); ax=f.add_axes([0.10,0.12,0.86,0.82])
for k,(fk,col) in enumerate([(15,LBL),(25,USBL),(50,SBL)]):
    s=M[:,k+1]; ax.plot(r,s,color=col,lw=2.4)
    x0=np.interp(-10,-s,r); ax.plot([x0],[10],'o',ms=9,color=col,mec=PAPER,mew=2)
    lab(ax,x0+0.15,11.5,f'{x0:.1f} km'.replace('.',','),color=INK,fs=px(22),va='bottom')
    xl=[8.5,4.3,3.3][k]; lab(ax,xl,np.interp(xl,r,s)+2.5,f'{fk} kHz',color=col,fs=px(20),fontweight='medium',va='bottom',rotation=[-12,-22,-50][k],rotation_mode='anchor')
ax.axhline(10,color=INK,lw=1.2,ls=(0,(4,3))); lab(ax,0.15,11,'limiar 10 dB',ha='left',va='bottom',fs=px(21),color=MUTED)
ax.axvspan(6.95,7.05,color=USBL,alpha=0.25); lab(ax,7.15,55,'Sonardyne MF\n20–34 kHz: 7 km',fs=px(20),color=MUTED,va='top')
ax.axvspan(10.95,11.05,color=LBL,alpha=0.25); lab(ax,11.15,55,'LMF 14–19,5 kHz:\n> 11 km',fs=px(20),color=MUTED,va='top')
ax.set_xlim(0,15); ax.set_ylim(-20,60); ax.set_xlabel('distância  [km]'); ax.set_ylabel('SNR após filtro adaptado  [dB]')
save(f,'enlace.png')

# C — HDOP LBL
G=np.loadtxt(D+'lbl_grid.csv',delimiter=','); H=np.loadtxt(D+'lbl_hdop.csv',delimiter=','); T=np.loadtxt(D+'lbl_track.csv',delimiter=',')
f=fig(700,700); ax=f.add_axes([0.13,0.11,0.84,0.84]); ax.grid(False)
lv=[1,1.2,1.5,2,3,5]
cs=ax.contourf(G[:,0],G[:,1],H,levels=[0.9,1.2,1.5,2,3,5,50],colors=['#D6ECE7','#B6DDD4','#8FCABD','#63B2A2','#36978A','#1A7568'])
cl=ax.contour(G[:,0],G[:,1],H,levels=[1.2,1.5,2,3,5],colors=PAPER,linewidths=1)
cl2=ax.contour(G[:,0],G[:,1],H,levels=[1.2,1.5,2,3],colors=PAPER,linewidths=0); ax.clabel(cl2,fmt=lambda v:'HDOP '+f'{v:g}'.replace('.',','),fontsize=px(16),colors=INK,manual=[(1050,1050),(1280,1280),(1430,1430),(1540,1540)])
lab(ax,500,500,'HDOP ≈ 1',ha='center',va='center',fs=px(18),color=INK,fontweight='medium')
ax.plot(T[:,0],T[:,1],color=INK,lw=1.4)
B=np.array([[0,0],[1000,0],[1000,1000],[0,1000]]); ax.plot(B[:,0],B[:,1],'s',ms=13,color=INK,mec=PAPER,mew=2)
ax.set_aspect('equal'); ax.set_xlabel('x  [m]'); ax.set_ylabel('y  [m]')
save(f,'hdop.png')

# D — ambiguidade de fase
th=np.linspace(-90,90,1200); s=np.sin(np.radians(th))
f=fig(900,600); ax=f.add_axes([0.11,0.13,0.85,0.80])
def wrap(p): return (p+np.pi)%(2*np.pi)-np.pi
for dl,col,name in [(0.5,LBL,'par curto  d = λ/2'),(2.0,SBL,'par longo  d = 2λ')]:
    p=wrap(2*np.pi*dl*s); p[np.abs(np.diff(p,prepend=p[0]))>np.pi]=np.nan; ax.plot(th,p,color=col,lw=2.4,label=name)
y0=wrap(2*np.pi*2.0*np.sin(np.radians(20)))
sols=[np.degrees(np.arcsin((y0+2*np.pi*k)/(2*np.pi*2.0))) for k in range(-3,4) if abs((y0+2*np.pi*k)/(2*np.pi*2.0))<=1]
ax.axhline(y0,color=INK,lw=1,ls=(0,(4,3)))
for a in sols: ax.plot([a],[y0],'o',ms=10,color=SBL,mec=PAPER,mew=2)
ax.plot([20],[y0],'o',ms=16,mfc='none',mec=INK,mew=2)
ax.axvspan(12,28,color=LBL,alpha=0.14,lw=0); lab(ax,27,-3.75,'estimativa do par curto',ha='left',va='center',fs=px(21),color=LBL)
ax.set_xlim(-90,90); ax.set_ylim(-4.0,3.9); ax.set_yticks([-np.pi,0,np.pi]); ax.set_yticklabels(['−π','0','π'])
ax.set_xlabel('ângulo de chegada θ  [°]'); ax.set_ylabel('Δφ medida')
ax.legend(loc='upper left',frameon=False,fontsize=px(21),ncol=2,bbox_to_anchor=(0,1.06))
save(f,'ambiguidade.png'); print('sols',sols)

# E — refração
E=np.loadtxt(D+'raio_erro.csv',delimiter=','); xs=E[:,0]
f=fig(1000,620); ax=f.add_axes([0.09,0.13,0.76,0.82])
for k,(zt,a) in enumerate([(500,0.45),(1000,0.7),(1900,1.0)]):
    ax.plot(xs,E[:,1+2*k],color=USBL,lw=2.4,alpha=a); lab(ax,xs[-1]+40,E[-1,1+2*k],f'alvo a {zt} m',va='center',fs=px(21),color=USBL)
    ax.plot(xs,E[:,2+2*k],color=LBL,lw=2.0,alpha=a,ls=(0,(4,2)))
lab(ax,900,32,'linha reta (sem ray tracing)',fs=px(22),color=USBL,fontweight='medium')
lab(ax,1600,8,'ray tracing com perfil de 10 dias depois',fs=px(22),color=LBL,fontweight='medium')
ax.set_xlim(0,3000); ax.set_ylim(-2,45); ax.set_xlabel('distância horizontal ao alvo  [m]'); ax.set_ylabel('erro horizontal  [m]')
save(f,'refracao.png'); print(E[[2,9,19,29],:])

# F — comparação vs profundidade
C=np.loadtxt(D+'comp.csv',delimiter=',')
f=fig(1000,640); ax=f.add_axes([0.10,0.13,0.71,0.82])
ser=[(1,LBL,'-','LBL  rede 1 km'),(2,SBL,'-','SBL  L = 20 m'),(3,SBL,(0,(4,2)),'SBL  L = 50 m'),(4,USBL,'-','USBL  0,1°'),(5,USBL,(0,(4,2)),'USBL  0,5°')]
for i,col,ls,name in ser:
    ax.loglog(C[:,0],C[:,i],color=col,lw=2.4,ls=ls,marker='o',ms=7,mec=PAPER,mew=1.5)
    lab(ax,C[-1,0]*1.12,C[-1,i],name,va='center',fs=px(21),color=INK)
ax.set_xlabel('profundidade  [m]'); ax.set_ylabel('erro horizontal RMS  [m]'); ax.set_xlim(90,3300)
ax.set_xticks([100,300,1000,3000]); ax.set_xticklabels(['100','300','1000','3000'])
ax.set_yticks([0.1,1,10]); ax.set_yticklabels(['0,1','1','10'])
save(f,'comparacao.png'); print(C)

# G — filtro adaptado
Mf=np.loadtxt(D+'mf.csv',delimiter=','); t=(Mf[:,0]-Mf[0,0])*1000
f=fig(1000,560); a1=f.add_axes([0.08,0.58,0.88,0.38]); a2=f.add_axes([0.08,0.12,0.88,0.38],sharex=a1)
a1.plot(t,Mf[:,1],color='#8C969E',lw=0.6); a1.set_ylabel('hidrofone'); a1.set_yticks([]); plt.setp(a1.get_xticklabels(),visible=False)
a2.plot(t,Mf[:,2],color=USBL,lw=2); a2.set_ylabel('|saída|'); a2.set_yticks([]); a2.set_xlabel('tempo  [ms]')
k=np.argmax(Mf[:,2]); lab(a2,t[k]+0.4,0.85,'pico = tempo de chegada\nfase no pico = ângulo',fs=px(21),va='top')
save(f,'filtro.png')

# H — Kalman
K=np.loadtxt(D+'ekf.csv',delimiter=',')
f=fig(760,640); ax=f.add_axes([0.12,0.12,0.84,0.84])
ax.plot(K[:,6],K[:,7],'.',ms=3,color='#A9B2B9'); ax.plot(K[:,2],K[:,3],color=SBL,lw=1.8); ax.plot(K[:,4],K[:,5],color=LBL,lw=2); ax.plot(K[:,0],K[:,1],color=INK,lw=1,ls=(0,(3,2)))
ax.set_aspect('equal'); ax.set_xlabel('x  [m]'); ax.set_ylabel('y  [m]')
save(f,'kalman.png')
e_dr=np.hypot(K[:,2]-K[:,0],K[:,3]-K[:,1]); e_k=np.hypot(K[:,4]-K[:,0],K[:,5]-K[:,1]); ok=~np.isnan(K[:,6]); e_l=np.hypot(K[ok,6]-K[ok,0],K[ok,7]-K[ok,1])
print('drift final',e_dr[-1],'ekf rms',np.sqrt(np.mean(e_k**2)),'lbl rms',np.sqrt(np.mean(e_l**2)), 'lbl median', np.median(e_l))

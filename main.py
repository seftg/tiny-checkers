import json,os,sys,urllib.request as U
E=os.getenv("MAKEFUN_ENV_URL") or sys.exit(1)
NB=[]
for i in range(32):
 r,c=i//4,(i%4)*2+(i//4&1);ns=[]
 for dr,dc in((1,1),(1,-1),(-1,1),(-1,-1)):
  a,b=r+dr,c+dc
  ns.append(a*4+b//2 if 0<=a<8 and 0<=b<8 else -1)
 NB.append(ns)
JP=[[(NB[i][d],NB[NB[i][d]][d])if (m:=NB[i][d])>=0 and NB[m][d]>=0 else None for d in range(4)]for i in range(32)]
TM=[11,14,14,11,9,12,12,9,12,17,17,12,17,24,24,17,24,33,33,24,34,44,44,34,48,58,58,48,0,0,0,0]
TK=[2,4,4,2,4,8,8,4,4,8,10,8,4,8,10,8,4,8,10,8,4,8,8,4,2,4,4,2,0,0,0,0]
TT={};ND=[0,0];INF=10**9;KL=[[0,0]]*80;HS={};RS=[1];OT=[]
EV=[[-250-TK[31-i],-100-TM[31-i],0,100+TM[i],250+TK[i]] for i in range(32)]
def ex(bd,sq,p,ds,path,s):
 g=False
 for d in ds:
  j=JP[sq][d]
  if j and bd[j[0]]*s<0 and bd[j[1]]==0:
   g=True;nb=bd[:];nb[j[1]]=p;nb[sq]=0;nb[j[0]]=0
   if abs(p)==1 and j[1]//4 in(0,7):OT.append(path+[j[1]])
   else:ex(nb,j[1],p,ds,path+[j[1]],s)
 if not g and len(path)>1:OT.append(path)
def dsf(p,s):return range(4)if abs(p)==2 else((0,1)if s>0 else(2,3))
def caps(b,s):
 OT.clear()
 for i in range(32):
  p=b[i]
  if p*s>0:ex(b,i,p,dsf(p,s),[i],s)
 return OT[:]
def quiet(b,s):
 out=[]
 for i in range(32):
  p=b[i]
  if p*s<=0:continue
  for d in dsf(p,s):
   n=NB[i][d]
   if n>=0 and b[n]==0:out.append([i,n])
 return out
def apply(b,path,s):
 nb=b[:];p=nb[path[0]];nb[path[0]]=0
 for a,z in zip(path,path[1:]):
  if abs(a//4-z//4)==2:nb[(a+z)//2+(a//4&1)]=0
 if abs(p)==1 and path[-1]//4 in(0,7):p=2*s
 nb[path[-1]]=p
 return nb
def ev(b,s):
 t=0;C=[0]*5
 for i in range(32):
  p=b[i];t+=EV[i][p+2];C[p+2]+=1
 d=RS[0]*(100*(C[3]-C[1])+250*(C[4]-C[0]))
 t+=RS[0]*3*(32-C[2])*((d<=-100)-(d>=100))
 if C[0]and C[4]and not(C[1]or C[3]):
  kd=C[4]-C[0]
  if abs(kd)>=2 and 1 in(C[4],C[0]):t=900 if kd>0 else -900
  else:t=25*kd
 return t*s
def search(b,s,dep,al,be,ply):
 ND[0]+=1
 if ND[0]>ND[1]:raise TimeoutError
 cs=caps(b,s)
 if dep<=0 and not cs:return ev(b,s)
 if dep<=0:dep=1
 key=(tuple(b),s);e=TT.get(key);tm=e[3]if e else None
 if e and e[0]>=dep and(e[2]==0 or e[2]==1 and e[1]>=be or e[2]==2 and e[1]<=al):return e[1]
 ms=cs if cs else quiet(b,s)
 if not ms:return -100000+ply
 a0=al
 if cs:ms.sort(key=lambda m:(sum(abs(b[(a+z)//2+(a//4&1)])for a,z in zip(m,m[1:])),len(m)),reverse=True)
 else:
  kk=KL[ply]
  ms.sort(key=lambda m:(m==tm,m in kk,HS.get((m[0],m[-1]),0)),reverse=True)
 if tm in ms:ms.remove(tm);ms.insert(0,tm)
 best=-INF;bm=None
 for i,m in enumerate(ms):
  nb=apply(b,m,s)
  if i==0:v=-search(nb,-s,dep-1,-be,-al,ply+1)
  else:
   rd=not cs and dep>=3 and i>=2
   v=-search(nb,-s,dep-2 if rd else dep-1,-al-1,-al,ply+1)
   if rd and v>al:v=-search(nb,-s,dep-1,-al-1,-al,ply+1)
   if al<v<be:v=-search(nb,-s,dep-1,-be,-al,ply+1)
  if v>best:best,bm=v,m
  if best>al:al=best
  if al>=be:
   if not cs:
    if m not in kk:KL[ply]=[m,kk[0]]
    HS[(m[0],m[-1])]=HS.get((m[0],m[-1]),0)+dep*dep
   break
 if bm and abs(best)<90000:TT[key]=(dep,best,(best>=be)+2*(best<=a0),bm)
 return best
def sq_i(n):return(int(n[1])-1)*4+(ord(n[0])-97)//2
def choose(position,legal):
 f=position.split()
 b=[[1,2,-1,-2,0]["bBwW.".find(ch)]for ch in f[0]];s=1 if f[1]=="b" else -1
 RS[0]=s
 roots=[[lm,apply(b,[sq_i(lm[i:i+2])for i in range(0,len(lm),2)],s),0]for lm in legal]
 if len(roots)==1:return roots[0][0]
 if len(TT)>250000:TT.clear()
 best=roots[0][0];ND[0]=0;ND[1]=14000;dep=3
 try:
  while dep<=25:
   cur,bv=best,-INF
   for i,r in enumerate(roots):
    v=-search(r[1],-s,dep,-INF if i==0 else -bv-1,INF if i==0 else -bv,1)
    if i and v>bv:v=-search(r[1],-s,dep,-INF,-bv,1)
    r[2]=v
    if v>bv:cur,bv=r[0],v
   best=cur;roots.sort(key=lambda r:-r[2]);dep+=1
 except TimeoutError:pass
 return best
def post(path,body):
 q=U.Request(E+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:return json.load(U.urlopen(q))
 except Exception:sys.exit(1)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})

# v4: real TT (depth/value/flag/move) + killer+history ordering, budget 14000
import json,os,sys,urllib.request as U,urllib.error as UE
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
NB=[];JP=[]
for i in range(32):
 r,c=i//4,(i%4)*2+(i//4&1);ns=[];js=[]
 for dr,dc in((1,1),(1,-1),(-1,1),(-1,-1)):
  a,b,x,y=r+dr,c+dc,r+2*dr,c+2*dc
  ns.append(a*4+b//2 if 0<=a<8 and 0<=b<8 else -1)
  js.append((a*4+b//2,x*4+y//2) if 0<=x<8 and 0<=y<8 else None)
 NB.append(ns);JP.append(js)
TM=[11,14,14,11,9,12,12,9,12,17,17,12,17,24,24,17,24,33,33,24,34,44,44,34,48,58,58,48,0,0,0,0]
TK=[2,4,4,2,4,8,8,4,4,8,10,8,4,8,10,8,4,8,10,8,4,8,8,4,2,4,4,2,0,0,0,0]
TT={};ND=[0,0];INF=10**9;KL=[[0,0]for _ in range(80)];HS={}
MD=[[-1]*32 for _ in range(32)]
for a in range(32):
 for j in JP[a]:
  if j:MD[a][j[1]]=j[0]
EV=[[-300-TK[31-i],-100-TM[31-i],0,100+TM[i],300+TK[i]] for i in range(32)]
def caps(b,s):
 out=[]
 for i in range(32):
  p=b[i]
  if p*s<=0:continue
  ds=range(4) if abs(p)==2 else((0,1) if s>0 else(2,3))
  def dfs(bd,sq,path):
   grew=False
   for d in ds:
    j=JP[sq][d]
    if j and bd[j[0]]*s<0 and bd[j[1]]==0:
     grew=True;nb=bd[:];nb[j[1]]=p;nb[sq]=0;nb[j[0]]=0
     if abs(p)==1 and j[1]//4 in(0,7):out.append(path+[j[1]])
     else:dfs(nb,j[1],path+[j[1]])
   if not grew and len(path)>1:out.append(path)
  dfs(b,i,[i])
 return out
def quiet(b,s):
 out=[]
 for i in range(32):
  p=b[i]
  if p*s<=0:continue
  for d in(range(4) if abs(p)==2 else((0,1) if s>0 else(2,3))):
   n=NB[i][d]
   if n>=0 and b[n]==0:out.append([i,n])
 return out
def moves(b,s):return caps(b,s)or quiet(b,s)
def apply(b,path,s):
 nb=b[:];p=nb[path[0]];nb[path[0]]=0
 for a,z in zip(path,path[1:]):
  if abs(a//4-z//4)==2:nb[MD[a][z]]=0
 if abs(p)==1 and path[-1]//4 in(0,7):p=2*s
 nb[path[-1]]=p
 return nb
def ev(b,s):
 t=0
 for i in range(32):t+=EV[i][b[i]+2]
 return t*s
def search(b,s,dep,al,be,ply):
 ND[0]+=1
 if ND[0]>ND[1]:raise TimeoutError
 cs=caps(b,s)
 if dep<=0 and not cs:return ev(b,s)
 if dep<=0:dep=1
 key=(tuple(b),s);e=TT.get(key);tm=None
 if e:
  tm=e[3]
  if e[0]>=dep and(e[2]==0 or e[2]==1 and e[1]>=be or e[2]==2 and e[1]<=al):return e[1]
 ms=cs if cs else quiet(b,s)
 if not ms:return -100000+ply
 a0=al
 if cs:ms.sort(key=lambda m:(sum(abs(b[MD[a][z]])for a,z in zip(m,m[1:])),len(m)),reverse=True)
 else:
  kk=KL[ply]
  ms.sort(key=lambda m:(m==tm,m in kk,HS.get((m[0],m[-1]),0)),reverse=True)
 if tm in ms:ms.remove(tm);ms.insert(0,tm)
 best=-INF;bm=None
 for m in ms:
  v=-search(apply(b,m,s),-s,dep-1,-be,-al,ply+1)
  if v>best:best,bm=v,m
  if best>al:al=best
  if al>=be:
   if not cs:
    if m not in kk:KL[ply]=[m,kk[0]]
    HS[(m[0],m[-1])]=HS.get((m[0],m[-1]),0)+dep*dep
   break
 if bm and abs(best)<90000:TT[key]=(dep,best,0 if a0<best<be else 1 if best>=be else 2,bm)
 return best
def sq_i(n):return(int(n[1])-1)*4+(ord(n[0])-97)//2
def choose(position,legal):
 f=position.split();mp={"b":1,"B":2,"w":-1,"W":-2,".":0}
 b=[mp[ch] for ch in f[0]];s=1 if f[1]=="b" else -1
 roots=[]
 for lm in legal:
  path=[sq_i(lm[i:i+2]) for i in range(0,len(lm),2)]
  roots.append([lm,apply(b,path,s),0])
 if len(roots)==1:return roots[0][0]
 if len(TT)>250000:TT.clear()
 best=roots[0][0];ND[0]=0;ND[1]=14000;dep=3
 try:
  while dep<=25:
   cur,bv=best,-INF
   for r in roots:
    v=-search(r[1],-s,dep,-INF,INF,1);r[2]=v
    if v>bv:cur,bv=r[0],v
   best=cur;roots.sort(key=lambda r:-r[2]);dep+=2
 except TimeoutError:pass
 return best
def post(path,body):
 q=U.Request(E+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with U.urlopen(q) as res:return json.load(res)
 except UE.HTTPError:sys.exit("http error")
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)

import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
D=((-1,-1),(-1,1),(1,-1),(1,1))
TT={}
N=[0]
BUDGET=6000
MATE=100000
def sq(i): return F[i%8]+str(i//8+1)
def idx(n): return (ord(n[1])-49)*8+ord(n[0])-97
def parse(p):
 s=p.split()[0];b=[0]*64
 for i,c in enumerate(s):
  if c!='.':
   r=i//4;f=(i%4)*2+r%2;b[r*8+f]=" bBwW".index(c)
 return b
def caps_from(b,i,s,path):
 p=b[i];r,f=i//8,i%8;out=[]
 for dr,df in D:
  if p%2 and dr!=1-2*s: continue
  r1,f1=r+dr,f+df
  if not(0<=r1<8 and 0<=f1<8): continue
  j=r1*8+f1;q=b[j]
  if q and q//3!=s:
   r2,f2=r+2*dr,f+2*df
   if 0<=r2<8 and 0<=f2<8:
    k=r2*8+f2
    if b[k]==0:
     nb=b[:];nb[i]=0;nb[j]=0
     if p%2 and r2==(7 if s==0 else 0):
      nb[k]=p+1;out.append(path+[k])
     else:
      nb[k]=p;m=caps_from(nb,k,s,path+[k])
      out.extend(m if m else [path+[k]])
 return out
def gen(b,s):
 caps=[]
 for i in range(64):
  p=b[i]
  if p and p//3==s: caps.extend(caps_from(b,i,s,[i]))
 if caps: return caps,True
 q=[]
 for i in range(64):
  p=b[i]
  if not p or p//3!=s: continue
  r,f=i//8,i%8
  for dr,df in D:
   if p%2 and dr!=1-2*s: continue
   r1,f1=r+dr,f+df
   if 0<=r1<8 and 0<=f1<8:
    j=r1*8+f1
    if b[j]==0: q.append([i,j])
 return q,False
def apply(b,path):
 nb=b[:];p=nb[path[0]];nb[path[0]]=0
 for a,c in zip(path,path[1:]):
  if abs(c//8-a//8)==2: nb[(a+c)//2]=0
 last=path[-1]
 if p%2 and last//8==(7 if p//3==0 else 0): p+=1
 nb[last]=p
 return nb
def ev(b,s):
 t=0
 for i,p in enumerate(b):
  if not p: continue
  v=100 if p%2 else 200;r=i//8;f=i%8
  if p%2:
   v+=(r if p<3 else 7-r)*6
   if (p<3 and r==0) or (p>2 and r==7): v+=8
  else: v+=int((3-abs(f-3.5)-abs(r-3.5))*2)
  t+=v if p<3 else -v
 return t if s==0 else -t
def quies(b,s,a,be):
 if not any(p and p//3==s for p in b): return -MATE
 st=ev(b,s)
 if st>=be: return be
 if st>a: a=st
 ms,cap=gen(b,s)
 if not cap: return a
 for m in ms:
  v=-quies(apply(b,m),1-s,-be,-a)
  if v>a: a=v
  if a>=be: break
 return a
def negamax(b,s,d,a,be):
 N[0]+=1
 if N[0]>BUDGET: raise TimeoutError
 ms,cap=gen(b,s)
 if not ms: return -MATE
 if d==0: return quies(b,s,a,be)
 key=(bytes(b),s)
 e=TT.get(key)
 if e and e[0]>=d:
  if e[2]==0: return e[1]
  if e[2]==1 and e[1]>a: a=e[1]
  if e[2]==2 and e[1]<be: be=e[1]
  if a>=be: return e[1]
 # order: captures first (victim value), then TT move
 def keyf(m):
  v=0
  for x,y in zip(m,m[1:]):
   if abs(y//8-x//8)==2: v+=100 if b[(x+y)//2]%2 else 200
  return -v
 ms.sort(key=keyf)
 if e and e[3] in ms: ms.remove(e[3]);ms.insert(0,e[3])
 best=-10**9;bm=ms[0];ao=a
 for m in ms:
  v=-negamax(apply(b,m),1-s,d-1,-be,-a)
  if v>best: best=v;bm=m
  if best>a: a=best
  if a>=be: break
 TT[key]=(d,best,0 if ao<best<be else (1 if best>=be else 2),bm)
 return best
def best_move(b,s,legal):
 paths=[[idx(m[i:i+2]) for i in range(0,len(m),2)] for m in legal]
 best=paths[0];N[0]=0
 try:
  for d in range(1,10):
   bb=-10**9;cur=best
   for m in paths:
    v=-negamax(apply(b,m),1-s,d-1,-10**9,-bb)
    if v>bb: bb=v;cur=m
   best=cur
   if N[0]>BUDGET: break
 except TimeoutError:
  pass
 return "".join(sq(i) for i in best)
def post(p,body):
 req=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(req) as r: return json.load(r)
while True:
 g=post("/game",{})
 if g["status"]=="done": break
 while g["status"]=="your_move":
  pos=g["position"];s=0 if pos.split()[1]=="b" else 1
  mv=best_move(parse(pos),s,g["legal_moves"])
  g=post("/move",{"game":g["game"],"move":mv})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print("done",file=sys.stderr)

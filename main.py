import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
D=((-1,-1),(-1,1),(1,-1),(1,1))
T={};K={};N=[0];B=9000;M=100000
def S(i):return F[i%8]+str(i//8+1)
def I(n):return (ord(n[1])-49)*8+ord(n[0])-97
def P(p):
 s=p.split()[0];b=[0]*64
 for i,c in enumerate(s):
  if c!='.':
   r=i//4;f=(i%4)*2+r%2;b[r*8+f]=" bBwW".index(c)
 return b
def C(b,i,s,p):
 q=b[i];r,f=i//8,i%8;o=[]
 for d,e in D:
  if q%2 and d!=1-2*s:continue
  a,c=r+d,f+e
  if 0<=a<8 and 0<=c<8:
   j=a*8+c;v=b[j]
   if v and v//3!=s:
    a2,c2=r+2*d,f+2*e
    if 0<=a2<8 and 0<=c2<8:
     k=a2*8+c2
     if b[k]==0:
      n=b[:];n[i]=0;n[j]=0
      if q%2 and a2==(7 if s==0 else 0):n[k]=q+1;o.append(p+[k])
      else:
       n[k]=q;m=C(n,k,s,p+[k]);o.extend(m if m else [p+[k]])
 return o
def G(b,s):
 c=[]
 for i in range(64):
  v=b[i]
  if v and v//3==s:c+=C(b,i,s,[i])
 if c:return c,1
 q=[]
 for i in range(64):
  v=b[i]
  if not v or v//3!=s:continue
  r,f=i//8,i%8
  for d,e in D:
   if v%2 and d!=1-2*s:continue
   a,cc=r+d,f+e
   if 0<=a<8 and 0<=cc<8 and b[a*8+cc]==0:q.append([i,a*8+cc])
 return q,0
def A(b,m):
 n=b[:];v=n[m[0]];n[m[0]]=0
 for a,c in zip(m,m[1:]):
  if abs(c//8-a//8)==2:n[(a+c)//2]=0
 l=m[-1]
 if v%2 and l//8==(7 if v//3==0 else 0):v+=1
 n[l]=v;return n
def E(b,s):
 t=0
 for i,v in enumerate(b):
  if not v:continue
  w=100 if v%2 else 200;r=i//8;f=i%8
  if v%2:
   w+=(r if v<3 else 7-r)*6
   if (v<3 and r==0) or (v>2 and r==7):w+=8
  else:w+=int((3-abs(f-3.5)-abs(r-3.5))*2)
  t+=w if v<3 else -w
 return t if s==0 else -t
def Q(b,s,a,be):
 if not any(v and v//3==s for v in b):return -M
 st=E(b,s)
 if st>=be:return be
 if st>a:a=st
 m,c=G(b,s)
 if not c:return a
 for x in m:
  v=-Q(A(b,x),1-s,-be,-a)
  if v>a:a=v
  if a>=be:break
 return a
def R(b,s,d,a,be,pl):
 N[0]+=1
 if N[0]>B:raise TimeoutError
 m,c=G(b,s)
 if not m:return -M
 if d==0:return Q(b,s,a,be)
 k=(bytes(b),s);e=T.get(k);kl=K.get(pl,())
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>a:a=e[1]
  if e[2]==2 and e[1]<be:be=e[1]
  if a>=be:return e[1]
 def f(x):
  v=0
  for y,z in zip(x,x[1:]):
   if abs(z//8-y//8)==2:v+=100 if b[(y+z)//2]%2 else 200
  return (-v,0 if x in kl else 1)
 m.sort(key=f)
 if e and e[3] in m:m.remove(e[3]);m.insert(0,e[3])
 best=-10**9;bm=m[0];ao=a
 for x in m:
  v=-R(A(b,x),1-s,d-1,-be,-a,pl+1)
  if v>best:best=v;bm=x
  if best>a:a=best
  if a>=be:
   if not c and x not in kl:K[pl]=(x,)+kl[:1]
   break
 T[k]=(d,best,0 if ao<best<be else (1 if best>=be else 2),bm)
 return best
def V(b,s,legal):
 ps=[[I(x[i:i+2]) for i in range(0,len(x),2)] for x in legal]
 best=ps[0];N[0]=0;sc={}
 try:
  for d in range(1,10):
   bb=-10**9;cur=best
   ps.sort(key=lambda p:-sc.get(tuple(p),0))
   for p in ps:
    v=-R(A(b,p),1-s,d-1,-10**9,-bb,0)
    sc[tuple(p)]=v
    if v>bb:bb=v;cur=p
   best=cur
   if N[0]>B:break
 except TimeoutError:pass
 return "".join(S(i) for i in best)
def O(p,body):
 q=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(q) as r:return json.load(r)
while True:
 g=O("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  pos=g["position"];s=0 if pos.split()[1]=="b" else 1
  mv=V(P(pos),s,g["legal_moves"])
  g=O("/move",{"game":g["game"],"move":mv})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print("done",file=sys.stderr)

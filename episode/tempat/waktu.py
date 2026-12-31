import json,re
from pathlib import Path
L=json.loads(Path('lines.json').read_text(encoding="utf-8"));W=json.loads(Path('suara/waktu.json').read_text(encoding="utf-8"))
end=lambda k:W[k]['words'][-1][2]
T={'d1':0.6};T['r1']=T['d1']+end('d1')+.25;T['d2']=T['r1']+end('r1')+.35;T['n1']=T['d2']+end('d2')+.4;T['n2']=T['n1']+end('n1')+.2;T['n3']=T['n2']+end('n2')+.3;T['r2']=T['n3']+end('n3')+.4;T['d3']=T['r2']+end('r2')+.45;T['r3']=T['d3']+end('d3')+.2;T['n4']=T['r3']+end('r3')+.45
def phrases(k):
 out=[];i=0
 for ph in L['lines'][k].split('|'):
  n=len(ph.split()); ws=W[k]['words'];out.append((ph,T[k]+ws[i][1],T[k]+ws[min(i+n,len(ws))-1][2]));i+=n
 return out
END=45.34
if __name__=="__main__":
 def stamp(t):
  ms=round(t*1000)
  return f"00:00:{ms//1000:02d},{ms%1000:03d}"
 Path("hasil").mkdir(exist_ok=True)
 with open("hasil/tempat.srt","w",encoding="utf-8") as f:
  i=0
  for k in T:
   assert [w[0] for w in W[k]["words"]]==L["lines"][k].replace("|","").split()
   for text,a,b in phrases(k):
    i+=1
    print(k,stamp(a),text.strip())
    print(i,stamp(a)+" --> "+stamp(b),text.strip(),"",sep="\n",file=f)
 print("END",END)

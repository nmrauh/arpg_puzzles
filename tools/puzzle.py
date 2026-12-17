import random, itertools, json
random.seed(7)
S=6;K=3;CAP=75
def item():
    while True:
        n=random.choice([2,2,3,3,3])
        els=random.sample(range(4),n)
        v=[0]*4
        for e in els: v[e]=random.choice(range(10,45,5))
        s=sum(v)
        if 45<=s<=60: return v
def dominated(a,b): return all(x<=y for x,y in zip(a,b)) and a!=b
best=None
for trial in range(40000):
    slots=[[item() for _ in range(K)] for _ in range(S)]
    if any(dominated(a,b) for sl in slots for a in sl for b in sl): continue
    sols=[];near=0
    for combo in itertools.product(range(K),repeat=S):
        tot=[sum(slots[s][combo[s]][e] for s in range(S)) for e in range(4)]
        capped=sum(t>=CAP for t in tot)
        if capped==4: sols.append(combo)
        elif capped==3 and min(tot)>=60: near+=1
        if len(sols)>1: break
    if len(sols)!=1: continue
    # greedy by item total shouldn't solve
    g=tuple(max(range(K),key=lambda i:sum(slots[s][i])) for s in range(S))
    if g==sols[0]: continue
    # solution should use no slot's "obvious" choice too often
    score=near
    if best is None or score>best[0]:
        best=(score,slots,sols[0]); print(trial,score,sols[0])
json.dump({'slots':best[1],'solution':best[2]},open('puzzle.json','w'))
for s,sl in zip(['helm','chest','pants','gloves','boots','shoulders'],best[1]): print(s,sl)

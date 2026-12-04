# >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
# Origin : written by the first ("author") instance of Claude Fable 5.2 on 2026-11-24.
# Source : 654/check_lemma1.py   (working directory of that instance)
# SHA-256 of the original file: d8ea268fd0483f85375d503726c61cb5581a0104a8eb90842609f6f594ad5ec6
# Licence: Apache-2.0 (see LICENSE).  Random exact tests of the line lemma.
# <<< 654-pub header
# brute-force sanity check of Lemma 1 (line lemma) on random integer configurations (exact arithmetic)
import random, itertools
random.seed(7)
def concyclic_free(P):
    for q in itertools.combinations(P,4):
        M=[[x*x+y*y,x,y,1] for x,y in q]
        def det(m):
            if len(m)==1: return m[0][0]
            return sum((-1)**j*m[0][j]*det([r[:j]+r[j+1:] for r in m[1:]]) for j in range(len(m)))
        if det(M)==0:
            col=all((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])==0 for a,b,c in itertools.combinations(q,3))
            if not col: return False
    return True
tests=0; viol=0
while tests<400:
    kind=random.choice(['two','gen'])
    if kind=='two':
        S=random.sample(range(-12,13),random.randint(3,6)); T=random.sample([t for t in range(-12,13) if t!=0],random.randint(3,6))
        A=[(s,0) for s in S]+[(0,t) for t in T]
    else:
        S=random.sample(range(-9,10),random.randint(3,5))
        others=set()
        while len(others)<random.randint(3,6):
            p=(random.randint(-9,9),random.randint(-9,9))
            if p[1]!=0: others.add(p)
        A=[(s,0) for s in S]+list(others)
    if not concyclic_free(A): continue
    tests+=1
    n=len(A); P=[a for a in A if a[1]==0]; onL2=all(a[0]==0 for a in A if a[1]!=0)
    for x in P:
        d2=lambda a:(a[0]-x[0])**2+(a[1]-x[1])**2
        D=len(set(d2(a) for a in A if a!=x))
        r=sum(1 for p in P if p[0]>x[0])
        M=sum(1 for p in P if p!=x for q in A if q[1]!=0 and d2(p)==d2(q))
        div=2 if onL2 else 3
        bound=len(P)-1-r+(n-len(P)-M)/div
        if D<bound-1e-9: viol+=1; print("VIOLATION",A,x,D,bound)
print("tests",tests,"violations",viol)

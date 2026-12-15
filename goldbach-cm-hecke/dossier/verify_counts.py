"""Independent integer counts, no external dependencies."""
from math import isqrt
for N in (16,64,1024,65536,262144,1048576):
    prime=bytearray(b'\x01')*N
    prime[:2]=b'\x00\x00'
    for p in range(2,isqrt(N-1)+1):
        if prime[p]:
            prime[p*p:N:p]=b'\0'*((N-1-p*p)//p+1)
    A=set()
    for p in range(3,N,2):
        if not prime[p] or p%8 not in (3,5): continue
        for u in range(1,isqrt((N-1)//p)+1,2):
            v,e=u,0
            while v%p==0: v//=p; e+=1
            if e%2==0: A.add(p*u*u)
    pairs=[(n,N-n) for n in A if n%8==3 and N-n in A]
    filtered=[sum(all(n%(l*l) and b%(l*l) for l in L) for n,b in pairs) for L in [(3,),(3,7),(3,5,7)]]
    print(N,len(pairs),*filtered,sum(prime[n] and prime[b] for n,b in pairs))

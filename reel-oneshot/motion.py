"""Reads the camera report of read.cjs (CAM=file): how smooth is the ride?"""
import json,sys,numpy as np
for f in sys.argv[1:]:
    v=np.array(json.load(open(f)));n=len(v);v=np.convolve(v,np.ones(3)/3,'same');q=6
    br=[i for i in range(q,n) if v[i-q]>1.0 and v[i]<.33*v[i-q]];st=[i for i in range(q,n) if v[i]>1.0 and v[i-q]<.33*v[i]];g=lambda L:sum(1 for k,i in enumerate(L) if k==0 or i-L[k-1]>5)
    print(f.split('/')[-1],'mean %.2f p50 %.2f p90 %.2f max %.1f screens/s | brakes %.1f starts %.1f per 10 s'%(v.mean(),np.median(v),np.percentile(v,90),v.max(),g(br)/n*300,g(st)/n*300))

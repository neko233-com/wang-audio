#!/usr/bin/env python3
"""Independent exact four-profile synthetic 27-sample byte oracle."""
from ResampleReference import PROFILES,resample
from struct import pack
from hashlib import sha256
samples=[((i*17)%23-11)*123456789 for i in range(27)]
for a,b in PROFILES:
 out=resample(samples,1,a,b);raw=pack("<"+"i"*len(out),*out);print(a,b,len(out),sha256(raw).hexdigest(),raw.hex())

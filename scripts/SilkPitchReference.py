#!/usr/bin/env python3
"""Independent integer RFC6716 Tables29–36 synthetic pitch oracle."""
from OpusEntropyReference import Ref
import json,struct
HIGH=[3, 3, 6, 11, 21, 30, 32, 19, 11, 10, 12, 13, 13, 12, 11, 9, 8, 7, 6, 4, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1]
LOW={8000: [64, 64, 64, 64], 12000: [43, 42, 43, 43, 42, 43], 16000: [32, 32, 32, 32, 32, 32, 32, 32]}
DELTA=[46, 2, 2, 3, 4, 6, 10, 15, 26, 38, 30, 22, 15, 10, 7, 6, 4, 4, 2, 2, 2]
PDF=[[143, 50, 63], [68, 12, 21, 17, 19, 22, 30, 24, 17, 16, 10], [91, 46, 39, 19, 14, 12, 8, 7, 6, 5, 5, 4], [33, 22, 18, 16, 15, 14, 14, 13, 13, 10, 9, 9, 8, 6, 6, 6, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1]]
CONTOUR=[[[0, 0], [1, 0], [0, 1]], [[0, 0, 0, 0], [2, 1, 0, -1], [-1, 0, 1, 2], [-1, 0, 0, 1], [-1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 1], [1, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, -1], [1, 0, 0, -1]], [[0, 0], [0, 1], [1, 0], [-1, 1], [1, -1], [-1, 2], [2, -1], [-2, 2], [2, -2], [-2, 3], [3, -2], [-3, 3]], [[0, 0, 0, 0], [0, 0, 1, 1], [1, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1], [1, 0, 0, 0], [-1, 0, 0, 1], [0, 0, 0, -1], [-1, 0, 1, 2], [1, 0, 0, -1], [-2, -1, 1, 2], [2, 1, 0, -1], [-2, 0, 0, 2], [-2, 0, 1, 3], [2, 1, -1, -2], [-3, -1, 1, 3], [2, 0, 0, -2], [3, 1, 0, -2], [-3, -1, 2, 4], [-4, -1, 1, 4], [3, 1, -1, -3], [-4, -1, 2, 5], [4, 2, -1, -3], [4, 1, -1, -4], [-5, -1, 2, 6], [5, 2, -1, -4], [-6, -2, 2, 6], [-5, -2, 2, 5], [6, 2, -1, -5], [-7, -2, 3, 8], [6, 2, -2, -6], [5, 2, -2, -5], [8, 3, -2, -7], [-9, -3, 3, 9]]]

def ref(raw,rate,ms,prior):
 d=Ref(raw);minimum=rate//500;maximum=minimum*9;step=rate//2000
 delta=d.symbol(DELTA) if prior is not None else -1
 absolute=delta<=0
 primary=(d.symbol(HIGH)*step+d.symbol(LOW[rate])+minimum) if absolute else prior+delta-9
 band=(rate!=8000)*2+(ms==20)
 i=d.symbol(PDF[band]);lags=[max(minimum,min(maximum,primary+x)) for x in CONTOUR[band][i]]
 return dict(primary=primary,index=i,absolute=absolute,delta=delta,data=struct.pack('<%dH'%len(lags),*lags).hex(),state=d.snapshot())
if __name__=='__main__':
 cases=[(bytes(8),8000,10,None),(bytes([255])*8,8000,20,None),(bytes.fromhex('12ab34cd56ef7890'),12000,10,None),(bytes([255])*8,16000,20,None),(bytes(8),12000,20,24),(bytes([255])*8,16000,20,298),(bytes.fromhex('31ab34cd56ef7890'),8000,20,16)]
 print(json.dumps([ref(*x) for x in cases],sort_keys=True))

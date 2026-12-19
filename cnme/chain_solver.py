"""Closed A -> B -> C chain, constant capture and decay rates in s^-1.
Synthetic numerical verification only; not a physical Ga inventory model.
"""
import math
import numpy as np
from scipy.integrate import solve_ivp

def solve(initial, capture, decay, duration, steps=128):
    y = np.asarray(initial, dtype=float)
    if y.shape != (3,) or not np.all(np.isfinite(y)) or np.any(y < 0):
        raise ValueError("Invalid initial inventory")
    if not all(math.isfinite(v) and v >= 0 for v in (capture, decay, duration)) or steps < 1:
        raise ValueError("Invalid rates, duration or steps")
    if duration == 0:
        return y.copy()
    def rhs(t, z):
        a,b,c = z
        return [-capture*a, capture*a-decay*b, decay*b]
    out = solve_ivp(rhs, (0,duration), y, method="DOP853",
                    rtol=1e-10, atol=1e-13, max_step=duration/steps)
    if not out.success:
        raise RuntimeError(out.message)
    return out.y[:,-1]

def benchmark():
    for k,d,t in [(0.2,0.7,3.), (0.4,0.4,2.), (0.,0.7,3.), (0.2,0.,3.)]:
        a=math.exp(-k*t)
        b=k*t*a if k==d else k*(a-math.exp(-d*t))/(d-k)
        expected=np.array([a,b,1-a-b])
        coarse=solve([1,0,0],k,d,t,128)
        fine=solve([1,0,0],k,d,t,256)
        for actual,ref in [(fine,expected),(coarse,fine)]:
            for x,y in zip(actual,ref):
                assert abs(x-y) < (0.001*abs(y) if abs(y)>1e-12 else 1e-12)
        assert abs(sum(fine)-1)<1e-8
        cooled=solve(fine,0,d,2.)
        target=np.array([fine[0],fine[1]*math.exp(-2*d),fine[2]+fine[1]*(-math.expm1(-2*d))])
        assert np.allclose(cooled,target,rtol=0.001,atol=1e-12)
        assert abs(sum(cooled)-1)<1e-8
        print(k,d,t, fine.tolist(), "PASS")
if __name__=="__main__":
    benchmark()

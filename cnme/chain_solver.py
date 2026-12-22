"""Closed A -> B -> C chain, constant capture and decay rates in s^-1.
Synthetic numerical verification only; not a physical Ga inventory model.
"""
import math
import numpy as np
from scipy.integrate import solve_ivp

def solve(initial, capture, decay, duration, steps=128, method="DOP853"):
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
    out = solve_ivp(rhs, (0,duration), y, method=method,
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
def solve_parallel(initial, capture, decay, duration, cooling=0., method="BDF", steps=128):
    """Independent closed chains, rates per chain in s^-1."""
    initial=np.asarray(initial,dtype=float)
    capture=np.asarray(capture,dtype=float)
    decay=np.asarray(decay,dtype=float)
    if initial.ndim!=2 or initial.shape[1]!=3 or len(initial)==0 or capture.shape!=(len(initial),) or decay.shape!=(len(initial),):
        raise ValueError("Expected one inventory and two rates per chain")
    if not math.isfinite(cooling) or cooling<0:
        raise ValueError("Invalid cooling duration")
    irradiated=np.stack([solve(y,k,d,duration,steps,method) for y,k,d in zip(initial,capture,decay)])
    cooled=np.stack([solve(y,0.,d,cooling,steps,method) for y,d in zip(irradiated,decay)])
    return irradiated,cooled

def parallel_benchmark():
    from scipy.linalg import expm
    initial=np.array([[0.6,0.,0.],[0.4,0.,0.]])
    capture=[1e-3,2e-3]
    decay=[1e3,0.7]
    duration=1000.
    cooling=3.
    expected=np.stack([expm(np.array([[-k,0,0],[k,-d,0],[0,d,0]])*duration)@y for y,k,d in zip(initial,capture,decay)])
    expected_cool=np.stack([expm(np.array([[0,0,0],[0,-d,0],[0,d,0]])*cooling)@y for y,d in zip(expected,decay)])
    results=[]
    for method in ("BDF","Radau"):
        coarse=solve_parallel(initial,capture,decay,duration,cooling,method,128)
        fine=solve_parallel(initial,capture,decay,duration,cooling,method,256)
        for actual,ref,previous in zip(fine,(expected,expected_cool),coarse):
            assert np.allclose(actual,ref,rtol=1e-3,atol=1e-12)
            assert np.allclose(actual,previous,rtol=1e-3,atol=1e-12)
            assert np.all(np.abs(actual.sum(axis=1)-initial.sum(axis=1))/initial.sum(axis=1)<1e-8)
            assert np.all(actual>=-1e-12)
        results.append(fine)
        print("parallel",method,"PASS",fine[0].tolist(),fine[1].tolist())
    assert np.allclose(results[0],results[1],rtol=1e-3,atol=1e-12)

if __name__=="__main__":
    benchmark()
    parallel_benchmark()

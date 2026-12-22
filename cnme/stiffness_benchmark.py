"""Synthetic stiffness benchmark; no material-specific inputs."""
import json
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm

def main():
    for ratio in (1e3,1e6,1e9):
        k,d,t=1e-3,1e-3*ratio,1000.
        matrix=np.array([[-k,0,0],[k,-d,0],[0,d,0]])
        initial=np.array([1.,0.,0.])
        ref=expm(matrix*t)@initial
        # Independent stable analytic reference for separated rates.
        a=np.exp(-k*t)
        b=k*(a-np.exp(-d*t))/(d-k)
        analytic=np.array([a,b,-np.expm1(-k*t)-b])
        assert np.allclose(ref,analytic,rtol=1e-3,atol=1e-12)
        for method in ("DOP853","Radau","BDF"):
            calls=0
            start=time.perf_counter()
            def rhs(_,y):
                nonlocal calls
                calls+=1
                if calls>200000:
                    raise RuntimeError("evaluation budget exceeded")
                return matrix@y
            try:
                results=[]
                for steps in (128,256):
                    out=solve_ivp(rhs,(0,t),initial,method=method,rtol=1e-10,
                                  atol=1e-13,max_step=t/steps)
                    if not out.success:
                        raise RuntimeError(out.message)
                    results.append(out.y[:,-1])
                fine=results[1]
                def agrees(x,y):
                    return bool(np.all(np.abs(x-y)<np.where(np.abs(y)>1e-12,1e-3*np.abs(y),1e-12)))
                passed=agrees(fine,analytic) and agrees(results[0],fine) and abs(sum(fine)-1)<1e-8
                status="PASS" if passed else "FAIL"
                error=float(np.max(np.abs(fine-analytic)))
            except RuntimeError as exc:
                status="BUDGET_EXCEEDED" if str(exc)=="evaluation budget exceeded" else "FAIL"
                error=None
            print(json.dumps(dict(ratio=ratio,method=method,status=status,calls=calls,seconds=time.perf_counter()-start,max_abs_error=error)),flush=True)
            if method in ("Radau","BDF") and status!="PASS":
                raise AssertionError("Implicit method failed frozen numerical gates")
if __name__=="__main__":
    main()

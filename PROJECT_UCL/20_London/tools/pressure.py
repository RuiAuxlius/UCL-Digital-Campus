"""Choose a point between frames to release Metal caches on unified memory.
The resident set alone misses compressed pages and a substantial share of the
GPU allocations. Darwin exposes the same physical charge as Activity Monitor.
"""
import ctypes,os,sys
from ctypes import c_int,c_uint64,c_size_t,byref
def snapshot():
    if sys.platform!='darwin':return {}
    lib=ctypes.CDLL(None)
    info=(c_uint64*12)()
    if lib.proc_pid_rusage(os.getpid(),0,byref(info))!=0:return {}
    pressure=c_int(0)
    size=c_size_t(ctypes.sizeof(c_int))
    lib.sysctlbyname(b'kern.memorystatus_vm_pressure_level',byref(pressure),byref(size),None,0)
    return dict(resident_mb=round(info[8]*1.e-6),footprint_mb=round(info[9]*1.e-6),pressure=int(pressure.value))
def recycle(reading,limit,frames,dt):
    if not limit or frames<=0:return False
    at=reading.get('footprint_mb',0)
    load=reading.get('pressure',0)
    # Maximise buffer reuse under normal pressure. Always allow exactly one
    # verified frame even on an already stressed machine before releasing.
    return (load>=4 or
            (load>=2 and frames>=4 and (at>limit*.88 and dt>58.)) or
            (at>=limit and frames>=5) or
            (at>=limit*1.16 and frames>=2))
if __name__=='__main__':
    print(snapshot())
    assert recycle(dict(footprint_mb=7100,pressure=2),6200,4,74)
    assert not recycle(dict(footprint_mb=6300,pressure=2),6750,3,59)
    assert recycle(dict(footprint_mb=8000,pressure=2),6750,2,35)
    assert not recycle(dict(footprint_mb=4200,pressure=1),6200,14,45)
    assert not recycle(dict(footprint_mb=7100,pressure=2),0,2,67)
    assert recycle(dict(footprint_mb=4500,pressure=4),6200,1,80)


def reserve_state(reading,minimum):
    """True only when the internal battery is discharging under the chosen reserve."""
    import re
    if not minimum:return False
    return any(int(v)<=minimum for v in re.findall(r'(\d+)%\s*;\s*discharging\b',reading))

_last_power=None
def reserve_check():
    """An optional per-command limit for long offline exposures on a notebook.
    Stop at a complete frame. No system power preferences are changed.
    """
    if sys.platform!='darwin':return
    minimum=int(os.environ.get('UCL_RENDER_RESERVE','0'))
    if not minimum:return
    global _last_power
    import time,subprocess
    assert 1<=minimum<=95
    now=time.monotonic()
    if _last_power is not None and now-_last_power<90:return
    _last_power=now
    try:
        state=subprocess.run(['/usr/bin/pmset','-g','batt'],text=True,timeout=4,capture_output=True)
    except (OSError,subprocess.TimeoutExpired):return
    if state.returncode==0 and reserve_state(state.stdout,minimum):
        print(f'Render reserve reached ({minimum}%). Power has priority. Frames saved.',flush=True)
        os._exit(58)

def wait_for_view(marker=None,halt=None):
    """Yield at a completed exposure to an active copy of UCL London.
    The shared read-only marker belongs to the same signed local bundle.
    Closing or defocusing the window drops its lock. Missing or unsupported
    locks never prevent an independent source-only rebuild.
    """
    reserve_check()
    if sys.platform!='darwin' or os.getenv('UCL_CONCURRENT_RENDER')=='1':return 0.
    import fcntl,time
    from pathlib import Path
    if marker is None:
        marker=Path(__file__).resolve().parents[1]/'Explore/UCL London.app/Contents/Resources/Origin.json'
    began=None
    while True:
        try:
            with Path(marker).open('rb')as f:
                try:
                    fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
                    break
                except BlockingIOError:pass
        except OSError:break
        if began is None:
            began=time.monotonic()
            print('Holding at a frame boundary for UCL London',flush=True)
        if halt and Path(halt).is_file():break
        time.sleep(.7)
        reserve_check()
    if began is None:return 0.
    elapsed=time.monotonic()-began
    print(f'Freed after {elapsed:.2f}s of interactive use',flush=True)
    return elapsed


"""System monitoring commands using psutil (if available)."""
import shutil, os
try:
    import psutil
except Exception:
    psutil = None

def cpu(args):
    """Show CPU usage. Usage: cpu"""
    if psutil is None:
        print('cpu: psutil not installed. Install requirements to use system monitoring.')
        return
    # show per-cpu and overall
    per = psutil.cpu_percent(interval=0.3, percpu=True)
    overall = psutil.cpu_percent(interval=0.1)
    print(f"Overall CPU: {overall}%")
    for i, p in enumerate(per):
        print(f" CPU{i}: {p}%")

def mem(args):
    """Show memory usage. Usage: mem"""
    if psutil is None:
        print('mem: psutil not installed. Install requirements to use system monitoring.')
        return
    vm = psutil.virtual_memory()
    total = vm.total
    used = vm.used
    free = vm.available
    print(f"Memory: {vm.percent}% used") 
    print(f"Total: {shutil._ntuple_diskusage if False else total}") 
    print(f"Used: {used}") 
    print(f"Available: {free}")

def ps(args):
    """List top processes sorted by CPU usage. Usage: ps [n]"""
    if psutil is None:
        print('ps: psutil not installed.')
        return
    n = 10
    if args:
        try:
            n = int(args[0])
        except Exception:
            pass
    procs = []
    for p in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent']):
        try:
            info = p.info
            procs.append(info)
        except Exception:
            pass
    # sort by cpu_percent desc
    procs.sort(key=lambda x: x.get('cpu_percent') or 0, reverse=True)
    print(f"Top {n} processes by CPU:")
    print(f"{'PID':>6} {'CPU%':>6} {'MEM%':>6} {'USER':>15} {'NAME'}") 
    for proc in procs[:n]:
        pid = proc.get('pid', '')
        cpu_p = proc.get('cpu_percent', 0)
        mem_p = proc.get('memory_percent', 0)
        user = proc.get('username', '')[:15]
        name = proc.get('name', '')
        print(f"{pid:6} {cpu_p:6.1f} {mem_p:6.1f} {user:15} {name}")

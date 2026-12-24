from pathlib import Path
import subprocess, os, time
root=Path(__file__).resolve().parent/"A4_Amplifier"
env=os.environ.copy(); env["KICAD_CONFIG_HOME"]=str(root/"compat_profile")
for exe,file in [("eeschema.exe","A4_Amplifier.kicad_sch"),("pcbnew.exe","A4_Amplifier.kicad_pcb")]:
    p=subprocess.Popen([str(Path(r"C:/Program Files/KiCad/10.0/bin")/exe),str(root/file)],env=env)
    time.sleep(12)
    rc=p.poll()
    print(exe,"RUNNING_OK" if rc is None else f"EXITED_{rc}")
    if rc is None:
        p.terminate()
        try: p.wait(timeout=5)
        except subprocess.TimeoutExpired: p.kill(); p.wait()

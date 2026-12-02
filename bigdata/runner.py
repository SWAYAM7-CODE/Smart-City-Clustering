import shutil, subprocess

def run(command, timeout=120):
    binary = command[0]
    if not shutil.which(binary): return {"ok": False, "message": f"{binary} is not installed or not on PATH.", "output": ""}
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=timeout, shell=False)
        return {"ok": proc.returncode == 0, "exit_code": proc.returncode, "message": "Command completed." if proc.returncode == 0 else "Command failed.", "output": (proc.stdout + proc.stderr)[-5000:]}
    except subprocess.TimeoutExpired: return {"ok": False, "exit_code": None, "message": "Command timed out.", "output": ""}
    except OSError as exc: return {"ok": False, "exit_code": None, "message": str(exc), "output": ""}

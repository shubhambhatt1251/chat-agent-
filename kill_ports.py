import os
import signal
import subprocess

def kill_port(port):
    try:
        result = subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode()
        for line in result.split('\n'):
            if f":{port}" in line and "LISTENING" in line:
                pid = line.strip().split()[-1]
                print(f"Killing PID {pid} on port {port}")
                os.system(f"taskkill /PID {pid} /F")
    except Exception as e:
        print(f"Port {port} may already be free: {e}")

kill_port(8000)
kill_port(8501)

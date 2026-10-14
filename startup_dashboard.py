import datetime
import subprocess
import psutil

def gpu_vram_usage():
    
    "Returns basic system matrics"
    try:

        result = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,nounits,noheader"],
        encoding='utf-8'
        )

        used,tota = map(result.strip().split(","))
        return round((used/total)*100)

    except:

        return 0.0;

def get_sys_dash():

    now = datetime.datetime.now()

    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    gpu = gpu_vram_usage()

    banner = (
        f"📅 {now.strftime('%Y-%m-%d')} | {now.strftime('%A')} | {now.strftime('%I:%M %p')}\n"
        f"🖥️  System Health: CPU {cpu}% | RAM {ram}% | GPU VRAM {gpu}% (Healthy)"
    )
    return banner
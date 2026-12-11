import subprocess
import os
import sys
import time

def run_services():
    print("Starting HMS Platform Services...")
    processes = []

    try:
    
        print("-> Booting Flask API...")
        flask_process = subprocess.Popen(
            [sys.executable, "app.py"],
            cwd=os.path.join(os.getcwd(), "backend")
        )
        processes.append(flask_process)

    
        print("-> Booting Celery Background Worker...")
        celery_process = subprocess.Popen(
            [sys.executable, "-m", "celery", "-A", "make_celery.celery", "worker", "--loglevel=info", "--pool=solo"],
            cwd=os.path.join(os.getcwd(), "backend")
        )
        processes.append(celery_process)


      
        print("-> Booting Celery Beat Scheduler...")
        celery_beat = subprocess.Popen(
            [sys.executable, "-m", "celery", "-A", "make_celery.celery", "beat", "--loglevel=info"],
            cwd=os.path.join(os.getcwd(), "backend")
        )
        processes.append(celery_beat)
     
        print("-> Booting Vue Frontend...")
        vue_process = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=os.path.join(os.getcwd(), "frontend"),
            shell=True 
        )
        processes.append(vue_process)

        print("\n=== All Services Running! ===")
        print("-> Frontend: http://localhost:5173")
        print("-> Backend API: http://localhost:5000/api")
        print("Press Ctrl+C to shut down all services.\n")

    
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nShutting down all services...")
        for p in processes:
            p.terminate()
        print("Goodbye!")

if __name__ == "__main__":
    run_services()
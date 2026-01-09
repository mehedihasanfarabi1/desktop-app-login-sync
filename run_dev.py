import subprocess
import time
import sys
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class ReloadHandler(FileSystemEventHandler):
    def on_modified(self, event):
        global process
        if event.src_path.endswith(".py"):
            process.kill()
            process = subprocess.Popen([sys.executable, "main.py"])

process = subprocess.Popen([sys.executable, "main.py"])

observer = Observer()
observer.schedule(ReloadHandler(), ".", recursive=True)
observer.start()

try:
    while True:
        time.sleep(30)
except KeyboardInterrupt:
    observer.stop()
observer.join()

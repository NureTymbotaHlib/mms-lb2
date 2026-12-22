"""Запускає програму: вивід іде на екран і в results/<назва>.txt.

python run.py 1_classification.py
"""
import os
import subprocess
import sys

args = sys.argv[1:]
name = "_".join([os.path.splitext(args[0])[0]] + args[1:])
os.makedirs("results", exist_ok=True)
os.makedirs("output", exist_ok=True)
env = dict(os.environ, TF_CPP_MIN_LOG_LEVEL="2", PYTHONWARNINGS="ignore",
           PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
with open("results/%s.txt" % name, "w", encoding="utf-8") as log, \
        open("results/%s_err.txt" % name, "w", encoding="utf-8") as err:
    process = subprocess.Popen([sys.executable] + args, stdout=subprocess.PIPE, stderr=err,
                               env=env, encoding="utf-8")
    for line in process.stdout:
        print(line, end="", flush=True)
        log.write(line)
code = process.wait()
if code != 0:
    print("ПОМИЛКА. Подробиці: results\\%s_err.txt" % name)
sys.exit(code)

import os
import subprocess


def status(host):
    # ruleid: dvg-command-injection
    subprocess.run(f"getent hosts {host}", shell=True)
    # ruleid: dvg-command-injection
    os.system("ping " + host)
    # ok: dvg-command-injection
    subprocess.run(["getent", "hosts", host])
    # ok: dvg-command-injection
    subprocess.run("uptime", shell=True)

import json
import sys
import signal
import subprocess

process=None

def destroyer(signum, frame):
    if process!=None:
        process.terminate()

arguments=sys.argv[1:]

if "<" in arguments:
    command=arguments[:arguments.index("<")]
    file_stdin=arguments[arguments.index("<")+1]
    stdin_file_opened=open(file_stdin, 'r', encoding='utf-8')
else:
    command=arguments
    stdin_file_opened=None

signal.signal(signal.SIGUSR1,destroyer)

process=subprocess.Popen(command,stdin=stdin_file_opened,stdout=subprocess.PIPE, text=True)
    
output_stdout,not_using_stderr=process.communicate()

if stdin_file_opened:
    stdin_file_opened.close()

result={"name": command[0], "code": process.returncode, "output": output_stdout}
if process.returncode<0:
    result["signal"]=signal.strsignal(-process.returncode)

print(json.dumps([result], ensure_ascii=False, indent=4))

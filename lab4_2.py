import json
import sys
import signal
import subprocess

prev=None
processes=[]

def destroyer(signum, frame):
    for i in processes:
        if i.poll() is None:
            i.terminate()

signal.signal(signal.SIGUSR1,destroyer)

arguments=sys.argv[1:]
print(arguments)
commands=[]

if '|' in arguments:
    current=[]
    for i in range(len(arguments)):
        if arguments[i]=='|':
            commands.append(current)
            current=[]
        else:
            current.append(arguments[i])
    commands.append(current)
else:
    commands.append(arguments)
print(commands)
for i in range(len(commands)):
    command=commands[i]
    if i==0:
        if "<" in command:
            file_stdin=command[command.index("<")+1]
            command=command[:command.index('<')]
            stdin=open(file_stdin, 'r', encoding='utf-8')
        else:
            stdin=None
    else:
        stdin=prev.stdout
    process=subprocess.Popen(command,stdin=stdin,stdout=subprocess.PIPE, text=True)
    processes.append(process)
    prev=process

for i in processes[:-1]:
    if i.stdout:
        i.stdout.close()

output,not_using_stderr=process.communicate()

for i in processes:
    i.wait()

result=[]
for n,i in enumerate(processes):
    result_current={"name": commands[n][0], "code": i.returncode}
    if n==(len(processes)-1):
        result_current["output"]=output
    if i.returncode < 0:
         result_current["signal"]=signal.strsignal(-i.returncode)
    result.append(result_current)

print(json.dumps(result, ensure_ascii=False, indent=4))
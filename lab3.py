import os
import json
import sys
import argparse

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('-P', '--pid', action='store_true')
    parser.add_argument('-u', '--uid', action='store_true')
    parser.add_argument('-g', '--gid', action='store_true')
    parser.add_argument('-e', '--env', action='append')
    parser.add_argument('-d', '--dir')
    parser.add_argument('-p', '--pos', type=int, action='append')
    parser.add_argument('positional', nargs='*')
    parser.add_argument('-f', '--file')
    args=parser.parse_args()
    result = {}
    if args.pid:
        result["pid"]=os.getpid()
    if args.uid:
        result["uid"]=os.getuid()
    if args.gid:
        result["gid"]=os.getgid()
    if args.env:
        environ={}
        for i in args.env:
            if i not in environ.keys():
                environ[i]=os.environ.get(i)
        result["env"]=environ
    if args.dir:
        try:
            os.chdir(args.dir)
        except Exception as e:
            sys.stderr.write(f'Ошибка. Невозможно сменить директорию: {e}\n')
            sys.exit(1)
        result['dir']=os.listdir()
    if args.pos:
        selected=[]
        for i in args.pos:
            if 0<=i<len(args.positional):
                selected.append(args.positional[i])
        result["pos"]=selected
    if args.file:
        if args.file=="-":
            result['file']=sys.stdin.read()
        else:
            try:
                with open (args.file, 'r', encoding='utf-8') as p:
                    result['file']=p.read()
            except Exception as e:
                sys.stderr.write(f'Ошибка. Невозможно считать файл {args.file}: {e}\n')
                sys.exit(1)
                
        
    print(json.dumps(result, ensure_ascii=False, indent=4))

if __name__ == '__main__': main()

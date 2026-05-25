import sys
import os
import select
import time

timers = []

def find_timer(name):
    for i, t in enumerate(timers):
        if t['name'] == name:
            return i
    return None

def add_timer(name, ttype, sec):
    idx = find_timer(name)
    timer = {
        'name': name,
        'type': ttype,
        'interval': sec,
        'next': time.monotonic() + sec
    }
    if idx is not None:
        timers[idx] = timer
    else:
        timers.append(timer)

def cancel_timer(name):
    idx = find_timer(name)
    if idx is not None:
        del timers[idx]
        print(f"CANCELLED {name}")

def list_timers():
    now = time.monotonic()
    for t in timers:
        print(f"{t['name']} {t['type']} {(t['next'] - now):.1f}")

def process_expired():
    now = time.monotonic()
    for t in timers[:]:
        if now >= t['next']:
            print(f"TIMEOUT {t['name']}")
            if t['type'] == 'periodic':
                t['next'] += t['interval']
            else:
                timers.remove(t)
    if not timers:
        return None
    return min(t['next'] - now for t in timers)



print("Команды: after <name> <seconds>, every <name> <seconds>, cancel <name>, list, quit")


while True:
    wait = process_expired()
    r, _, _ = select.select([sys.stdin], [], [], wait)
    if sys.stdin in r:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]

        if cmd == 'quit':
            print("BYE")
            sys.exit(0)
        elif cmd == 'list':
            list_timers()
        elif cmd in ('after', 'every'):
            name, sec_str = parts[1], parts[2]
            sec = float(sec_str)
            ttype = 'once' if cmd == 'after' else 'periodic'
            add_timer(name, ttype, sec)
            print(f"OK {line}")
        elif cmd == 'cancel':
            cancel_timer(parts[1])

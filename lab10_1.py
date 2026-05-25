import subprocess, redis

INTERFACE = 'enp0s3'

def run(cmd):
    subprocess.run(cmd, capture_output=True, text=True)

def sync(r):
    out = subprocess.run(['ip', 'neigh', 'show', 'dev', INTERFACE],capture_output=True, text=True).stdout
    print(out)
    cur = {}
    for line in out.splitlines():
        if 'PERMANENT' in line:
            print(line)
            parts = line.split()
            ip = parts[0]
            idx = parts.index('lladdr')
            mac = parts[idx + 1]
            cur[ip] = mac

    cfg = {}
    for k, v in r.hgetall('neigh-config').items():
        cfg[k.decode()] = v.decode()

    for ip in list(cur):
        if ip not in cfg:
            print('del')
            run(['ip', 'neigh', 'del', ip, 'dev', INTERFACE])

    for ip, mac in cfg.items():
        print('replace')
        print(ip)
        print(mac)
        run(['ip', 'neigh', 'replace', ip, 'lladdr', mac, 'dev', INTERFACE, 'nud', 'permanent'])

def handle(r, msg):
    data = msg['data'].decode()
    ip = data[len('neigh-'):]

    mac = r.hget('neigh-config', ip)
    if mac:
        run(['ip', 'neigh', 'replace', ip, 'lladdr', mac.decode(), 'dev', INTERFACE, 'nud', 'permanent'])
    else:
        run(['ip', 'neigh', 'del', ip, 'dev', INTERFACE])

r = redis.Redis(decode_responses=False)
sync(r)

p = r.pubsub()
p.subscribe('config-change')
for msg in p.listen():
    if msg['type'] == 'message':
        handle(r, msg)

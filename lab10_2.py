import subprocess
import redis
from pyroute2 import IPRoute
from pyroute2.netlink.rtnl import RTM_NEWNEIGH, RTM_DELNEIGH, ndmsg, RTMGRP_NEIGH


INTERFACE = 'enp0s3'

def mac_str(mac):
    if isinstance(mac, bytes):
        return mac.hex(':')
    return mac

def get_initial():
    out = subprocess.run(['ip', 'neigh', 'show', 'dev', INTERFACE], capture_output=True, text=True).stdout
    entries = {}
    for line in out.splitlines():
        parts = line.split()
        ip = parts[0]
        if 'lladdr' in parts:
            idx = parts.index('lladdr')
            mac = parts[idx + 1]
        else:
            continue
        state = parts[-1] 
        if state == 'REACHABLE':
            entries[ip] = mac
    return entries

r = redis.Redis(decode_responses=False)
r.delete('neigh-state')

init = get_initial()
for ip, mac in init.items():
    r.hset('neigh-state', ip, mac)




ip_route = IPRoute()
ip_route.bind(groups=RTMGRP_NEIGH)


print('netlink listening')
while True:
    for msg in ip_route.get():
        print(msg)
        if str(msg['event']) not in ('RTM_NEWNEIGH', 'RTM_DELNEIGH'):
            continue

        dst = msg.get_attr('NDA_DST')
        lladdr = msg.get_attr('NDA_LLADDR')
        state = msg.get('state', 0)

        if state & ndmsg.NUD_PERMANENT:  
            continue

        if str(msg['event']) == 'RTM_NEWNEIGH':
            if state & ndmsg.NUD_REACHABLE and lladdr:
                mac = mac_str(lladdr)
                old = r.hget('neigh-state', dst)
                if old is None or old.decode() != mac:
                    r.hset('neigh-state', dst, mac)
                    r.publish('state-change', f'neigh-{dst}')
            else:
                if r.hexists('neigh-state', dst):
                    r.hdel('neigh-state', dst)
                    r.publish('state-change', f'neigh-{dst}')

        elif msg['event'] == RTM_DELNEIGH:
            if r.hexists('neigh-state', dst):
                r.hdel('neigh-state', dst)
                r.publish('state-change', f'neigh-{dst}')

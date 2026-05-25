import redis
import os
import subprocess


def create_vlan(master,vlan_id):
    name=f"{master}.{vlan_id}"
    subprocess.run(['ip','link','add','link',master,'name',name,'type','vlan','id',vlan_id])

def set_admin_state(name, state):
    action='up' if state =='1' else 'down'
    subprocess.run(['ip','link','set',name,action])

def get_oper_state(name):
    with open(f'/sys/class/net/{name}/operstate') as f:
        state = f.read().strip()
    return '1' if state == 'up' else '0'

def get_ifindex(name):
    with open(f'/sys/class/net/{name}/ifindex') as f:
        return f.read().strip()

def status(prefix):
    oper_state_data = {}
    ifindex_data = {}
    existing = [name for name in os.listdir('/sys/class/net') if name.startswith(prefix)]
    for name in existing:
        oper_state_data[name] = get_oper_state(name)
        ifindex_data[name] = get_ifindex(name)
    return existing,oper_state_data,ifindex_data


r=redis.Redis(decode_responses=True)

master=r.get('master')
vlans=r.lrange('vlans',0,-1)
admin_state=r.hgetall('admin-state')

prefix = f"{master}."


existing,oper_state_data,ifindex_data=status(prefix)

for vlan_id in vlans:
    name=f'{master}.{vlan_id}'
    if not name in existing:
        create_vlan(master, vlan_id)

for name in admin_state:
    state=admin_state.get(name)
    set_admin_state(name,state)

existing,oper_state_data,ifindex_data=status(prefix)

r.delete('oper-state','ifindex')
print(oper_state_data)
for key, value in oper_state_data.items():
    r.hset('oper-state', key, value)
for key, value in ifindex_data.items():   
    r.hset('ifindex',key, value)

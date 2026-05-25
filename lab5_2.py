import json
from scapy.all import sniff, IP, ICMP

store=sniff(filter='icmp')

sessions={}


for packet in store:
    if IP in packet and ICMP in packet:
        seq=packet[ICMP].seq
        time_take=packet.time
        type=packet[ICMP].type
        id=hex(packet[ICMP].id)
        src=packet[IP].src
        dst=packet[IP].dst
        if id not in sessions:
            sessions[id]={'id': id,'src':src,'dst':dst,'requests':{},'responses':[]}
        if type==8:
            sessions[id]['requests'][seq]={'time':time_take}
        elif type==0:
            if seq in sessions[id]['requests']:    
                sessions[id]['responses'].append(time_take-sessions[id]['requests'][seq]['time'])
    
for i in sessions:
    sessions[i]['nrequests']=len(sessions[i]['requests'])
    sessions[i]['nresponses']=len(sessions[i]['responses'])
    if sessions[i]['responses']:
        sessions[i]['min-rtt']=min(sessions[i]['responses'])
        sessions[i]['max-rtt']=max(sessions[i]['responses'])
    del sessions[i]['requests']
    del sessions[i]['responses']
print(json.dumps(sessions, ensure_ascii=False, indent=4))
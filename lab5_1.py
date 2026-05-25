import json
import signal
import time
import sys
from scapy.all import sniff, IP, Ether

def worker(packet):
    if Ether in packet:
        ip=packet[IP].src
        mac=packet[Ether].src
        dictionary[ip]={'mac': mac, 'last_time':time.time()}

def signal_handler (signum, frame):
    result={}
    current_time=time.time()
    for i in dictionary:
        if (current_time-dictionary[i]['last_time']<=5):
            result[i]={'mac': dictionary[i]['mac'], 'age':current_time-dictionary[i]['last_time']}
    print(json.dumps(result, ensure_ascii=False, indent=4))
    sys.exit(0)

dictionary={}

signal.signal(signal.SIGINT, signal_handler)

sniff(filter='ip',prn=worker, store=False)
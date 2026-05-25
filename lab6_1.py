from scapy.all import IP, UDP, send, sniff, Raw

target = "djxmmx.net"
pkt = IP(dst=target) / UDP(sport=12345, dport=17) 
send(pkt)
ans = sniff(filter="udp and src port 17", timeout=3, count=1)
if ans: 
    print(ans[0][Raw].load.decode())
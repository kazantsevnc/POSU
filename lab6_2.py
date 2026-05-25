from scapy.all import IP, TCP, sr1, send, sniff, Raw

target = "test.rebex.net"
port = 21

seq_c = 1000
ack_c = 0

print(f"Инициализация: seq_c={seq_c}, ack_c={ack_c}")


syn = IP(dst=target) / TCP(dport=port, flags='S', seq=seq_c)
syn_ack = sr1(syn)

seq_s = syn_ack[TCP].seq
ack_s = syn_ack[TCP].ack
print(f"SYN-ACK: seq_s={seq_s}, ack_s={ack_s}")


seq_c = ack_s
ack_c = seq_s + 1
print(f"После SYN: seq_c={seq_c}, ack_c={ack_c}")


ack_pkt = IP(dst=target) / TCP(dport=port, sport=syn_ack[TCP].dport, seq=seq_c, ack=ack_c, flags='A')

send(ack_pkt)
print(f"ACK отправлен: seq={seq_c}, ack={ack_c}")


banner = sniff(filter=f"tcp and src port {port} and dst port {syn_ack[TCP].dport}", timeout=2, count=1)


if banner:
    banner_len = len(banner[0][Raw].load)
    print(f"Приветствие: длина={banner_len}, содержимое: {banner[0][Raw].load[:50]!r}")
    ack_c += banner_len
    seq_s += banner_len
    print(f"После приветствия: seq_s={seq_s}, ack_s={ack_s}, seq_c={seq_c}, ack_c={ack_c}")


cmd = "SYST\r\n"
cmd_len = len(cmd)
print(f"Отправка SYST (длина {cmd_len})")
syst_pkt = IP(dst=target) / TCP(dport=port, sport=syn_ack[TCP].dport, seq=seq_c, ack=ack_c, flags='PA') / cmd

send(syst_pkt)
seq_c += cmd_len
ack_s += cmd_len
print(f"После отправки SYST: seq_c={seq_c}, ack_c={ack_c}, ожидаем ack_s={ack_s}")


resp = sniff(filter=f"tcp and src port {port} and dst port {syn_ack[TCP].dport}", timeout=2, count=1)


if resp:
    resp_len = len(resp[0][Raw].load)
    line = resp[0][Raw].load.decode().split('\r\n')[0]
    print(f"Ответ SYST: длина={resp_len}, строка={line}")
    ack_c += resp_len
    seq_s += resp_len
    print(f"После ответа: seq_s={seq_s}, ack_s={ack_s}, seq_c={seq_c}, ack_c={ack_c}")
    print("Server system info:", line[4:].strip())



print(f"Отправка FIN: seq={seq_c}, ack={ack_c}")
fin_pkt = IP(dst=target) / TCP(dport=port, sport=syn_ack[TCP].dport, seq=seq_c, ack=ack_c, flags='FA')
send(fin_pkt)
print("FIN отправлен")

import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.connect(('127.0.0.1', 10000))
sock.send(b"READY") 

while True:
    try:
        message = sock.recv(1024).decode().strip()
        if message == 'Q':
            print('Quitting')
            break
        elif message.startswith('T'):
            t = float(message.split()[1])
            sock.settimeout(t)
            print(f'Setting timeout to {t}')
        else:
            print(f"Response from ('127.0.0.1', 10000): {message}")
    except socket.timeout:
        print('Timeout expired, quitting')
        break

sock.close()

import socket
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('server')
parser.add_argument('user')
parser.add_argument('password')
parser.add_argument('file')
args = parser.parse_args()

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((args.server, 21))
print(s.recv(1024).decode().strip())

s.send(f'USER {args.user}\r\n'.encode())
print(s.recv(1024).decode().strip())

s.send(f'PASS {args.password}\r\n'.encode())
print(s.recv(1024).decode().strip())

s.send(b'PASV\r\n')
ans = s.recv(1024).decode()
print(ans.strip())

start = ans.find('(')
end = ans.find(')')
numbers_str = ans[start+1:end]
numbers = numbers_str.split(',')
h1, h2, h3, h4, p1, p2 = map(int, numbers)
ip = f'{h1}.{h2}.{h3}.{h4}'
port = p1 * 256 + p2

data = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
data.connect((ip, port))

s.send(f'RETR {args.file}\r\n'.encode())
print(s.recv(1024).decode().strip())

with open('ftp_out', 'wb') as f:
    while True:
        chunk = data.recv(1024)
        if not chunk:
            break
        f.write(chunk)

data.close()

print(s.recv(1024).decode().strip())

s.send(b'QUIT\r\n')
print(s.recv(1024).decode().strip())
s.close()

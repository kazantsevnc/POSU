import socket
import select

storage = {'/op1': '0', '/op2': '0'}
server_main = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_main.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_main.bind(('', 10000))
server_main.listen(5)
server_main.setblocking(False)

clients = []

def send(socket, code, body=''):
    message = f"HTTP/1.1 {code}\r\nContent-Type: text/plain\r\nContent-Length: {len(body)+1}\r\n\r\n{body}\n"
    socket.send(message.encode())

while True:
    read_set, _, _ = select.select([server_main] + clients, [], [])

    if server_main in read_set:
        conn, _ = server_main.accept()
        clients.append(conn)
    for client in clients[:]:
        if client in read_set:
            data = client.recv(4096)
            if not data:
                client.close()
                clients.remove(client)
                continue

            lines = data.decode().split('\r\n')
            print(lines)

            first = lines[0].split()
            method = first[0]
            resources = first[1]

            index = -1
            for i, line in enumerate(lines):
                if line == '':
                    index = i
                    break
            
            
            if index != -1:
                body = lines[index+1] 
            else: 
                body=''

            if resources not in ('/op1', '/op2', '/calculate'):
                send(client, '404 Not Found')
            elif resources in ('/op1', '/op2'):
                if method == 'GET':
                    send(client, '200 Ok', storage[resources])
                elif method == 'PUT':
                    storage[resources] = body
                    send(client, '200 Ok')
                else:
                    send(client, '405 Not Allowed')
            else:
                if method != 'POST':
                    send(client, '405 Not Allowed')
                else:
                    op = '+'
                    for line in lines[1:index]:
                        if 'Operation' in line:
                            _ , op = line.split(': ', 1)
                            break
                    try:
                        a = float(storage['/op1'])
                        b = float(storage['/op2'])
                        if op == '+':
                            res = a + b
                        elif op == '-':
                            res = a - b
                        elif op == '*':
                            res = a * b
                        elif op == '/':
                            if b != 0:
                                res = a / b 
                            else:
                                raise Exception
                        send(client, '200 Ok', str(res))
                    except:
                        send(client, '400 Bad Request')

            client.close()
            clients.remove(client)
import socket

main_socket=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
main_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR,1)
main_socket.bind(("", 10000))
main_socket.listen(5)

storage={}

while True:
    client_socket, client_addr = main_socket.accept()

    print(f"Подключен клиент {client_addr}")

    buffer=b''
    while True:
        data=client_socket.recv(1024)
        if data == b'':
            break
        buffer+=data
        while b'\n' in buffer:
            line, buffer = buffer.split(b'\n',1)
            line_str=line.decode('utf-8')
            line_list=line_str.split(' ',2)
            if not line_list:
                continue
            if line_list[0]=='W':
                storage[line_list[1]]=line_list[2]
            elif line_list[0]=='R':
                client_socket.send((storage[line_list[1]]+'\n').encode('utf-8'))
    client_socket.close()
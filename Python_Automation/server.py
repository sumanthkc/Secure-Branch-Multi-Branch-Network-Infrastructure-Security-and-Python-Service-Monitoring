
import socket

HOST = "192.168.158.128"
PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

server.bind((HOST, PORT))
server.listen(5)

print(f"SecureBranch server listening on {HOST}:{PORT}")

while True:
    conn, addr = server.accept()

    print(f"Connection received from: {addr}")

    data = conn.recv(1024)

    if data:
        print("Received:", data.decode())
    else:
        print("Monitoring probe detected: TCP connection successful")

    if data:
        conn.sendall(b"SecureBranch server received your message!")

    conn.close()

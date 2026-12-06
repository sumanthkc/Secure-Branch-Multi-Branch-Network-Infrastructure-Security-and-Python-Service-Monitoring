
import socket

SERVER_IP = "192.168.158.128"
SERVER_PORT = 5000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

print("Connecting to SecureBranch server...")

client.connect((SERVER_IP, SERVER_PORT))

message = "Hello from Windows! This is SecureBranch network testing."

client.sendall(message.encode())

response = client.recv(1024).decode()

print("Server response:", response)

client.close()

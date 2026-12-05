import socket

HOST = "127.0.0.1"
PORT = 5050

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
print("Connected. Type a command, or 'quit' to exit.")

while True:
    message = input("> ")
    if message.lower() == "quit":
        break
    client.sendall(message.encode())
    response = client.recv(4096).decode()
    print(response)

client.close()
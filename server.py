#!/usr/bin/python3
import socket
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64

def decrypt_message(encrypted_msg, key, iv):
    cipher = AES.new(key.encode('utf-8'), AES.MODE_CBC, iv.encode('utf-8'))
    decrypted = unpad(cipher.decrypt(base64.b64decode(encrypted_msg)), AES.block_size)
    return decrypted.decode('utf-8')

def encrypt_message(message, key, iv):
    cipher = AES.new(key.encode('utf-8'), AES.MODE_CBC, iv.encode('utf-8'))
    encrypted = cipher.encrypt(pad(message.encode('utf-8'), AES.block_size))
    return base64.b64encode(encrypted).decode('utf-8')

def recv_line(sock):
    data = b''
    while True:
        chunk = sock.recv(1)
        if not chunk or chunk == b'\n':
            break
        data += chunk
    return data.decode('utf-8')

serversocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

host = "localhost"
port = 9999

serversocket.bind((host, port))
serversocket.listen(5)

print(f"[SERVER] Server is running on {host}:{port}")
print("[SERVER] Waiting for client connection...")

while True:
    clientsocket, addr = serversocket.accept()
    print(f"\n[SERVER] Got a connection from {addr}")
    
    try:
        client_name = recv_line(clientsocket)
        print(f"[SERVER] Client name: {client_name}")

        key = recv_line(clientsocket)
        print(f"[SERVER] Received Key: {key}")

        iv = recv_line(clientsocket)
        print(f"[SERVER] Received IV: {iv}")

        while True:
            encrypted_msg = recv_line(clientsocket)

            if not encrypted_msg:
                break

            print(f"\n[SERVER] Encrypted message received: {encrypted_msg}")

            decrypted_msg = decrypt_message(encrypted_msg, key, iv)
            print(f"[SERVER] Decrypted message: {decrypted_msg}")

            if decrypted_msg.strip() == "[stop chat]":
                print(f"[SERVER] Client {client_name} ended the chat.")
                break

            response = f"Server received your message"
            encrypted_response = encrypt_message(response, key, iv)
            print(f"[SERVER] Sending encrypted response: {encrypted_response}")
            clientsocket.sendall((encrypted_response + '\n').encode('utf-8'))
            
    except Exception as e:
        print(f"[SERVER] Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        clientsocket.close()
        print(f"[SERVER] Connection closed with {addr}\n")
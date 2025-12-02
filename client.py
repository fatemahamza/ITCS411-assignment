#!/usr/bin/python3
import socket
import sys
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64

def encrypt_message(message, key, iv):
    cipher = AES.new(key.encode('utf-8'), AES.MODE_CBC, iv.encode('utf-8'))
    encrypted = cipher.encrypt(pad(message.encode('utf-8'), AES.block_size))
    return base64.b64encode(encrypted).decode('utf-8')

def decrypt_message(encrypted_msg, key, iv):
    cipher = AES.new(key.encode('utf-8'), AES.MODE_CBC, iv.encode('utf-8'))
    decrypted = unpad(cipher.decrypt(base64.b64decode(encrypted_msg)), AES.block_size)
    return decrypted.decode('utf-8')

def recv_line(sock):
    data = b''
    while True:
        chunk = sock.recv(1)
        if not chunk or chunk == b'\n':
            break
        data += chunk
    return data.decode('utf-8')

if len(sys.argv) != 3:
    print("Usage: python3 client.py <host> <port>")
    print("Example: python3 client.py localhost 9999")
    sys.exit(1)

host = sys.argv[1]
port = int(sys.argv[2])

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

print(f"[CLIENT] Connecting to {host}:{port}...")
s.connect((host, port))
print("[CLIENT] Connected to server!\n")

client_name = input("Enter your name: ")
print(f"\n[CLIENT] Name before encryption: {client_name}")

s.sendall((client_name + '\n').encode('utf-8'))

key = "1234567890123456"
print(f"[CLIENT] Key used: {key}")

s.sendall((key + '\n').encode('utf-8'))

iv = "abcdefghijklmnop"
print(f"[CLIENT] IV used: {iv}")

s.sendall((iv + '\n').encode('utf-8'))

print(f"\n[CLIENT] Name after encryption would be: {encrypt_message(client_name, key, iv)}")
print("\nType your messages below. Type [stop chat] to exit.\n")

while True:
    msg = input("You: ")
    
    encrypted_msg = encrypt_message(msg, key, iv)
    print(f"[CLIENT] Encrypted message: {encrypted_msg}")

    s.sendall((encrypted_msg + '\n').encode('utf-8'))

    if msg.strip() == "[stop chat]":
        print("[CLIENT] Chat ended.")
        break

    encrypted_response = recv_line(s)
    print(f"[CLIENT] Encrypted response: {encrypted_response}")

    decrypted_response = decrypt_message(encrypted_response, key, iv)
    print(f"[CLIENT] Decrypted response: {decrypted_response}\n")

s.close()
import socket
import threading
import json

HOST = "127.0.0.1"
PORT = 65432

clients = {}


def send_keys_update():
    try:
        keys = {}

        for client, info in clients.items():
            keys[str(info["addr"])] = info["public_key"]

        keys_json = json.dumps(keys).encode()

        for client in list(clients.keys()):
            try:
                client.send(keys_json)
            except:
                pass

    except Exception as e:
        print("Key update error:", e)


def broadcast(message, sender_socket):
    dead_clients = []

    for client in clients:
        if client != sender_socket:
            try:
                client.send(message)
            except:
                dead_clients.append(client)

    for client in dead_clients:
        try:
            client.close()
        except:
            pass

        if client in clients:
            del clients[client]


def handle_client(client_socket):
    try:
        pubkey_data = client_socket.recv(4096).decode()

        clients[client_socket] = {
            "public_key": pubkey_data,
            "addr": client_socket.getpeername()
        }

        print(
            f"Public key received from "
            f"{clients[client_socket]['addr']}"
        )

        send_keys_update()

        while True:
            message = client_socket.recv(8192)

            if not message:
                break

            broadcast(message, client_socket)

    except Exception as e:
        print("Client error:", e)

    finally:
        if client_socket in clients:
            print(
                f"Disconnected: "
                f"{clients[client_socket]['addr']}"
            )

            del clients[client_socket]

        try:
            client_socket.close()
        except:
            pass

        send_keys_update()


def start_server():
    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind((HOST, PORT))
    server.listen(10)

    print("=" * 40)
    print(f"Server started on {HOST}:{PORT}")
    print("Waiting for connections...")
    print("=" * 40)

    while True:
        client_socket, addr = server.accept()

        print(f"New connection: {addr}")

        thread = threading.Thread(
            target=handle_client,
            args=(client_socket,)
        )

        thread.daemon = True
        thread.start()


if __name__ == "__main__":
    start_server()
import socket
import random
import threading



def bit_flip(data):
    binary = ''.join(format(ord(c), '08b') for c in data)
    pos = random.randint(0, len(binary) - 1)
    flipped = list(binary)
    flipped[pos] = '1' if flipped[pos] == '0' else '0'


    result = ''
    for i in range(0, len(flipped), 8):
        byte = ''.join(flipped[i:i+8])
        if len(byte) == 8:
            result += chr(int(byte, 2))
    return result

def char_substitution(data):
    if len(data) == 0:
        return data
    pos = random.randint(0, len(data) - 1)
    chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
    new_char = random.choice(chars)
    return data[:pos] + new_char + data[pos+1:]


def char_deletion(data):
    if len(data) == 0:
        return data
    pos = random.randint(0, len(data) - 1)
    return data[:pos] + data[pos+1:]




def char_insertion(data):
    pos = random.randint(0, len(data))
    chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
    new_char = random.choice(chars)
    return data[:pos] + new_char + data[pos:]

def char_swapping(data):
    if len(data) < 2:
        return data
    pos = random.randint(0, len(data) - 2)
    data_list = list(data)
    data_list[pos], data_list[pos+1] = data_list[pos+1], data_list[pos]
    return ''.join(data_list)


def multiple_bit_flips(data):
    binary = ''.join(format(ord(c), '08b') for c in data)
    flipped = list(binary)
    num_flips = random.randint(2, 5)

    for _ in range(num_flips):
        pos = random.randint(0, len(binary) - 1)
        flipped[pos] = '1' if flipped[pos] == '0' else '0'



    result = ''
    for i in range(0, len(flipped), 8):
        byte = ''.join(flipped[i:i+8])
        if len(byte) == 8:
            result += chr(int(byte, 2))
    return result

def burst_error(data):
    if len(data) < 3:
        return data

    burst_length = random.randint(3, min(8, len(data)))
    start_pos = random.randint(0, len(data) - burst_length)


    chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()'
    corrupted = ''.join(random.choice(chars) for _ in range(burst_length))


    return data[:start_pos] + corrupted + data[start_pos + burst_length:]

def inject_error(data):
    error_methods = [
        ('Bit Flip', bit_flip),
        ('CharacterSubstitution', char_substitution),
        ('CharacterDeletion', char_deletion),
        ('CharacterInsertion', char_insertion),
        ('CharacterSwapping', char_swapping),
        ('Multiple Bit Flips', multiple_bit_flips),
        ('Burst Error', burst_error)
    ]

    method_name, method_func = random.choice(error_methods)
    corrupted_data = method_func(data)
    return corrupted_data, method_name


def handle_client(conn, addr):
    try:
        data = conn.recv(4096).decode()
        conn.close()

        if not data:
            return


        parts = data.split('|')
        if len(parts) != 3:
            print("Invalid packet format")
            return



        original_data, method, control_info = parts

        corrupted_data, error_method = inject_error(original_data)

        corrupted_packet = f"{corrupted_data}|{method}|{control_info}"

        print(f"\n Packet Received from {addr} ")
        print(f"OriginalData: {original_data}")
        print(f"ErrorApplied: {error_method}")
        print(f"CorruptedData: {corrupted_data}")
        print(f"Forwarding to Client2")

        try:
            client2_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client2_sock.connect(('localhost', 6000))
            client2_sock.send(corrupted_packet.encode())
            client2_sock.close()
        except Exception as e:
            print(f"Error forwarding to Client2: {e}")

    except Exception as e:
        print(f"Error handling client: {e}")



def start_server():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind(('localhost', 5000))
    server_sock.listen(5)

    print(" Server Started ")
    print("Listening on localhost:5000")
    print("Waiting for Client1...\n")

    try:
        while True:
            conn, addr = server_sock.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.daemon = True
            thread.start()

    except KeyboardInterrupt:
        print("\n\nServer shutting down")
    finally:
        server_sock.close()

if __name__ == '__main__':
    start_server()

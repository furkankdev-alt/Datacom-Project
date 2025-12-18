import socket
import threading


def parity_even(text):
    binary = ''.join(format(ord(c), '08b') for c in text)
    ones = binary.count('1')
    return '0' if ones % 2 == 0 else '1'

def parity_odd(text):
    binary = ''.join(format(ord(c), '08b') for c in text)
    ones = binary.count('1')
    return '1' if ones % 2 == 0 else '0'

def parity_2d(text):
    while len(text) < 64:
        text += ' '

    matrix = []
    for i in range(8):
        row = text[i*8:(i+1)*8]
        matrix.append(row)



    row_parities = []
    for row in matrix:
        binary = ''.join(format(ord(c), '08b') for c in row)
        ones = binary.count('1')
        row_parities.append('0' if ones % 2 == 0 else '1')

    col_parities = []
    for col in range(8):
        column_chars = ''.join(matrix[row][col] for row in range(8))
        binary = ''.join(format(ord(c), '08b') for c in column_chars)
        ones = binary.count('1')
        col_parities.append('0' if ones % 2 == 0 else '1')

    result = ''.join(row_parities) + ''.join(col_parities)
    return format(int(result, 2), '04X')


def crc16(data):
    poly = 0x1021
    crc = 0xFFFF
    for byte in data.encode():
        crc ^= (byte << 8)
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ poly
            else:
                crc <<= 1
            crc &= 0xFFFF
    return format(crc, '04X')
def hamming_code(text):
    result = []

    for char in text:
        bits = format(ord(char), '08b')

        for i in range(0, 8, 4):
            d = bits[i:i+4]
            if len(d) < 4:
                d = d.ljust(4, '0')

            d1, d2, d3, d4 = [int(b) for b in d]


            p1 = d1 ^ d2 ^ d4
            p2 = d1 ^ d3 ^ d4
            p4 = d2 ^ d3 ^ d4

            encoded = [p1, p2, d1, p4, d2, d3, d4]
            result.extend(encoded)

    binary_str = ''.join(str(b) for b in result)
    hex_len = (len(binary_str) + 3) // 4
    return format(int(binary_str, 2), f'0{hex_len}X')

def checksum(text):
    data = text.encode()
    if len(data) % 2 != 0:
        data += b'\x00'




    total = 0
    for i in range(0, len(data), 2):
        word = (data[i] << 8) + data[i+1]
        total += word
        while total > 0xFFFF:
            total = (total & 0xFFFF) + (total >> 16)

    checksum_value = total ^ 0xFFFF
    return format(checksum_value, '04X')

def verify_data(data, method, sent_control):
    methods = {
        'PARITY_EVEN': parity_even,
        'PARITY_ODD': parity_odd,
        '2D_PARITY': parity_2d,
        'CRC16': crc16,
        'HAMMING': hamming_code,
        'CHECKSUM': checksum
    }

    if method not in methods:
        print(f"UnknownMethod: {method}")
        return


    computed_control = methods[method](data)

    print(f"\nReceivedData        : {data}")
    print(f"Method               : {method}")
    print(f"Sent Check Bits      : {sent_control}")
    print(f"Computed Check Bits  : {computed_control}")

    if sent_control == computed_control:
        print(f"Status               : DATA CORRECT")
    else:
        print(f"Status               : DATA CORRUPTED")
    print()


def handle_connection(conn, addr):
    try:
        packet = conn.recv(4096).decode()
        conn.close()

        if not packet:
            return

        parts = packet.split('|')
        if len(parts) != 3:
            print("Invalid packet format")
            return



        data, method, sent_control = parts
        verify_data(data, method, sent_control)

    except Exception as e:
        print(f"Error: {e}")

def start_receiver():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind(('localhost', 6000))
    server_sock.listen(5)

    print("Receiver Started")
    print("Listening on localhost:6000")
    print("Waiting for packets\n")

    try:
        while True:
            conn, addr = server_sock.accept()
            thread = threading.Thread(target=handle_connection, args=(conn, addr))
            thread.daemon = True
            thread.start()

    except KeyboardInterrupt:
        print("\n\nReceiver shutting down")
    finally:
        server_sock.close()

if __name__ == '__main__':
    start_receiver()

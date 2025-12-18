import socket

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

def send_data():
    print("\n DataSender \n")




    text = input("Enter text: ")

    print("\nSelect error detection method:")
    print("1. Parity Bit (Even)")
    print("2. Parity Bit (Odd)")
    print("3. 2D Parity")
    print("4. CRC16")
    print("5. Hamming Code")
    print("6. Checksum")

    choice = input("\nYour choice (1-6): ")

    methods = {
        '1': ('PARITY_EVEN', parity_even),
        '2': ('PARITY_ODD', parity_odd),
        '3': ('2D_PARITY', parity_2d),
        '4': ('CRC16', crc16),
        '5': ('HAMMING', hamming_code),
        '6': ('CHECKSUM', checksum)
    }



    if choice not in methods:
        print("Invalid choice")
        return

    method_name, method_func = methods[choice]
    control_info = method_func(text)

    packet = f"{text}|{method_name}|{control_info}"

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 5000))
        sock.send(packet.encode())
        sock.close()



        print(f"\n PackeSent ")
        print(f"Data: {text}")
        print(f"Method: {method_name}")
        print(f"ControlInfo: {control_info}")
        print(f"FullPacket: {packet}")

    except Exception as e:
        print(f"Error: {e}")




if __name__ == '__main__':
    try:
        send_data()
    except KeyboardInterrupt:
        print("\n\nExiting...")

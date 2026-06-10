import socket
import re
import datetime
import threading

Host = input("Enter the IP address: ")
while True:
    try:
        start_port = int(input("Enter the starting port number: "))
        end_port = int(input("Enter the last port number: "))
        if(start_port >= 0 and end_port <= 65535 and start_port <= end_port):
            break
        else:
            print("Enter valid port number!")
    except:
        print("Enter valid port number!")

lock = threading.Lock()  
counter = 0

def receive_data(host, port):
    global counter  # Fix 2: needed to modify outer counter

    object_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    object_socket.settimeout(1)

    result = object_socket.connect_ex((Host, port))

    services = {  
        20: "FTP(Data), [TCP]",
        21: "FTP(Control), [TCP]",
        22: "SSH, [TCP]",
        23: "Telnet, [TCP]",
        25: "SMTP, [TCP]",
        53: "DNS, [UDP]",
        67: "DHCP, [UDP]",
        68: "DHCP, [UDP]",
        69: "TFTP, [UDP]",
        80: "HTTP, [TCP]",
        110: "POP3, [TCP]",
        123: "NTP, [UDP]",
        143: "IMAP4, [TCP]",
        161: "SNMP, [UDP]",
        162: "SNMP, [UDP]",
        179: "BGP, [TCP]",
        443: "HTTPS, [TCP]",
        445: "SMB, [TCP]",
        514: "Syslog, [UDP]",
        587: "SMTP(Auth), [TCP]",
        636: "LDAPS, [TCP/UDP]",
        993: "IMAPS, [TCP]",
        995: "POP3S, [TCP]",
        3306: "MySQL, [TCP]",
        3389: "RDP, [TCP/UDP]",
        5432: "PostgreSQL, [TCP]",
        6379: "Redis, [TCP]",
        8080: "HTTP Proxy/Alt, [TCP]",
        27017: "MongoDB, [TCP]",
        9000: "PHP-FPM, [TCP]"
    }

    if result == 0:
        with lock:
            counter += 1
        service = services.get(port, "Unknown")  
        print(f"port {port} is open --> {service}")
        try:
            receiver = object_socket.recv(1024) 
            data = re.search(r"\b\S\w+", receiver.decode(errors="ignore"))  
            if data:
                print(f"  Banner: {data.group()}")
        except:
            pass

    object_socket.close()  

print(f"Scan started at: {datetime.datetime.now()}")

thread = []

for port in range(start_port, end_port + 1):
    t = threading.Thread(target=receive_data, args=(Host, port))  # Fix 7: receive_data not recieve_data
    t.start()
for t in thread:
    t.join()




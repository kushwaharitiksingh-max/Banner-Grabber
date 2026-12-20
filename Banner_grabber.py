import datetime
import socket
import threading

SERVICES = {
    20: "FTP-Data",
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    445: "SMB",
    3306: "MySQL",
    5432: "PostgreSQL",
    6379: "Redis",
    8080: "HTTP-Alt",
    27017: "MongoDB",
}

lock = threading.Lock()
semaphore = threading.Semaphore(100)  # Cap concurrent sockets
open_count = 0


def build_probe(port: int) -> bytes | None:
    if port in (80, 8080):
        return b"HEAD / HTTP/1.0\r\nHost: localhost\r\n\r\n"
    if port == 23:
        return b"\r\n"
    return None


def clean_banner(raw: bytes) -> str:
    text = raw.decode("utf-8", errors="replace")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    joined = " | ".join(lines[:3])
    return "".join(ch if ch.isprintable() else "." for ch in joined)[:180]


def grab_banner(target: str, port: int) -> None:
    global open_count

    with semaphore:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2.0)
        try:
            if sock.connect_ex((target, port)) != 0:
                return

            service = SERVICES.get(port, "Unknown")
            banner = ""

            # 1) Try passive banner first (SSH, FTP, SMTP, etc.)
            try:
                data = sock.recv(1024)
                if data:
                    banner = clean_banner(data)
            except socket.timeout:
                pass

            # 2) If silent, send a lightweight protocol probe (HTTP, etc.)
            if not banner:
                probe = build_probe(port)
                if probe:
                    try:
                        sock.sendall(probe)
                        data = sock.recv(1024)
                        if data:
                            banner = clean_banner(data)
                    except OSError:
                        pass

            with lock:
                open_count += 1
                if banner:
                    print(f"[OPEN] {port}/tcp ({service}) -> {banner}")
                else:
                    print(f"[OPEN] {port}/tcp ({service}) -> <no banner>")
        except OSError:
            pass
        finally:
            sock.close()


def get_port_range() -> tuple[int, int]:
    while True:
        try:
            start = int(input("Enter starting port: "))
            end = int(input("Enter ending port: "))
            if 0 <= start <= end <= 65535:
                return start, end
        except ValueError:
            pass
        print("Enter a valid port range (0-65535).")


def main() -> None:
    target = input("Enter target IP (lab only): ").strip()
    start_port, end_port = get_port_range()

    start_time = datetime.datetime.now()
    print(f"Banner grab started at {start_time} on {target}")

    threads = []
    for port in range(start_port, end_port + 1):
        t = threading.Thread(target=grab_banner, args=(target, port), daemon=True)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    elapsed = datetime.datetime.now() - start_time
    print(f"Done. Open ports found: {open_count} (elapsed: {elapsed})")


if __name__ == "__main__":
    main()

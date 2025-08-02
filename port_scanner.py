import socket
from concurrent.futures import ThreadPoolExecutor
import argparse
import threading
import ipaddress

# Shared list and lock for thread-safe appends
open_ports = []
lock = threading.Lock()

def scan_port(ip, port):
    try:
        with socket.socket() as sock:
            sock.settimeout(1)
            sock.connect((ip, port))
            with lock:
                open_ports.append(port)
            print(f"[+] Port {port} is open")
    except (socket.timeout, ConnectionRefusedError, OSError):
        # Port is closed or unreachable, ignore silently
        pass
    except Exception as e:
        print(f"[!] Unexpected error on port {port}: {e}")

def main():
    parser = argparse.ArgumentParser(description="Simple Python Port Scanner")
    parser.add_argument("--target", help="Target IP address", required=True)
    parser.add_argument("--ports", help="Port range, e.g. 1-1024", default="1-1024")
    args = parser.parse_args()

    # Validate IP address
    try:
        ip = str(ipaddress.ip_address(args.target))
    except ValueError:
        print("[-] Invalid IP address")
        return

    # Validate port range
    try:
        start_port, end_port = map(int, args.ports.split("-"))
        if not (1 <= start_port <= 65535 and 1 <= end_port <= 65535) or start_port > end_port:
            raise ValueError
    except ValueError:
        print("[-] Invalid port range. Use format like 20-80 with ports between 1 and 65535.")
        return

    print(f"Scanning {ip} from port {start_port} to {end_port}...\n")

    with ThreadPoolExecutor(max_workers=100) as executor:
        for port in range(start_port, end_port + 1):
            executor.submit(scan_port, ip, port)

        executor.shutdown(wait=True)  # Wait for all scans to finish

    if not open_ports:
        print("[-] All scanned ports are closed.")
    else:
        print(f"\n[✓] Scan complete. Open ports: {sorted(open_ports)}")

if __name__ == "__main__":
    main()

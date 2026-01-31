# ----------- LIBRARIES -----------------
import socket
import subprocess
import platform
from concurrent.futures import ThreadPoolExecutor, as_completed

# ----------- BANNER --------------------
BANNER = r"""
   _____                _   _      _   
  / ____|              | \ | |    | |  
 | (___   __ ___      _|  \| | ___| |_ 
  \___ \ / _` \ \ /\ / / . ` |/ _ \ __|
  ____) | (_| |\ V  V /| |\  |  __/ |_ 
 |_____/ \__,_| \_/\_/ |_| \_|\___|\__| 
"""
print(BANNER)
print(" ( SAWNET - Network Scanner ) \n".center(45))

# ----------- CONFIG --------------------
NETWORK_PREFIX = input("Enter network prefix (example: 192.168.1.): ").strip()
START_HOST = 1
END_HOST = 254

PORTS = [21, 22, 23, 25, 53, 80, 110, 139, 143, 443, 445, 8080]

PING_THREADS = 50
PORT_THREADS = 20
TIMEOUT = 1

# -------- PING --------
def ping_host(ip):
    system = platform.system().lower()

    if system == "windows":
        cmd = ["ping", "-n", "1", "-w", "500", ip]
    else:
        cmd = ["ping", "-c", "1", "-W", "1", ip]

    result = subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    return result.returncode == 0

# ------ BANNER GRAB -------
def grab_banner(ip, port):
    try:
        sock = socket.socket()
        sock.settimeout(TIMEOUT)
        sock.connect((ip, port))

        # Generic probe
        try:
            sock.sendall(b"\r\n")
        except:
            pass

        data = sock.recv(1024)
        sock.close()

        if data:
            return data.decode(errors="ignore").strip()
    except:
        pass

    return None

# ----------- PORT SCAN ----------
def scan_port(ip, port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(TIMEOUT)

        if sock.connect_ex((ip, port)) == 0:
            sock.close()
            banner = grab_banner(ip, port)
            return port, banner
        sock.close()
    except:
        pass

    return None

# ----------- HOST SCAN -----------
def scan_host(ip):
    print(f"\n[+] Host alive: {ip}")

    with ThreadPoolExecutor(max_workers=PORT_THREADS) as executor:
        futures = [executor.submit(scan_port, ip, p) for p in PORTS]

        for future in as_completed(futures):
            result = future.result()
            if result:
                port, banner = result
                if banner:
                    print(f"    [OPEN] {port:<5} | {banner}")
                else:
                    print(f"    [OPEN] {port}")

# ---------- MAIN ----------
def main():
    print(f"\n[-] Scanning network: {NETWORK_PREFIX}{START_HOST}-{END_HOST}\n")
    live_hosts = []
    with ThreadPoolExecutor(max_workers=PING_THREADS) as executor:
        futures = {
            executor.submit(ping_host, f"{NETWORK_PREFIX}{i}"): f"{NETWORK_PREFIX}{i}"
            for i in range(START_HOST, END_HOST + 1)
        }
        for future in as_completed(futures):
            ip = futures[future]
            if future.result():
                live_hosts.append(ip)
                print(f"[+] {ip} is alive")

    # ---- Port Scan ----
    for ip in live_hosts:
        scan_host(ip)

    print("\n[-] Scan completed.")

if __name__ == "__main__":
    main()

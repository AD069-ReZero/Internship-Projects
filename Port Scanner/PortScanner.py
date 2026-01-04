import socket
import concurrent.futures
import sys

RED = '\033[91m'
GREEN = '\033[92m'
RESET = '\033[0m'

def format_port_result(results):
    formatted_results = 'Port Scan Results:\n'
    formatted_results += '{:<8} {:<15} {:<10}\n'.format('Port', 'Service', 'Status')
    formatted_results += '-' * 8 + '\n'
    for port, service_name, banner, status in results:
        if status:
            formatted_results += f"{RED}{port:<8} {service_name:<15} {'open':<10}{RESET}\n"
            if banner:
                banner_lines = banner.split('\n')
                for line in banner_lines:
                    formatted_results += f"{GREEN}{'':<8}{line}{RESET}\n"
    return formatted_results

def get_banner(sock):
    try:
       sock.settimeout(1)
       banner = sock.recv(1024).decode().strip()
       return banner
    except:
        return ''

def scan_ports(target_ip, port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1) 
        result = sock.connect_ex((target_ip, port))
        if result == 0:
            try:
                service_name = socket.getservbyport(port, 'tcp')
            except:
                service_name = "Unknown Service"
            banner = get_banner(sock)
            return port, service_name, banner, True
        else:
            return port, '', '', False
    except:
        return port, '', '', False
    finally:
        sock.close()

def port_scanner(target_host,start_port,end_port):
    target_ip = socket.gethostbyname(target_host)
    print(f'Starting Scan on Host: {target_ip}')
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=400) as executor:
        future_to_port = {executor.submit(scan_ports, target_ip, port): port for port in range(start_port, end_port + 1)}
        total_port = end_port - start_port + 1
        for i, future in enumerate(concurrent.futures.as_completed(future_to_port), start=1):
            port, service_name, banner, status = future.result()
            results.append((port, service_name, banner, status))
            sys.stdout.write(f'\rScanning Progress: {i}/{total_port} ports scanned')
            sys.stdout.flush()
    sys.stdout.write('\n')
    print(format_port_result(results))

if __name__ == '__main__':
    print("Welcome to the Port Scanner!")
    target_host = input("Enter Target Host (IP or Domain): ")
    start_port = int(input("Enter Start Port: "))
    end_port = int(input("Enter End Port: "))

    port_scanner(target_host, start_port, end_port)
    




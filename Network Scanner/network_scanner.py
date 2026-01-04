import scapy.all as scapy
import socket
import threading
from queue import Queue
import ipaddress

def scan(ip, result_queue):
    ARP_request = scapy.ARP(pdst=ip)
    broadcast = scapy.Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = broadcast / ARP_request
    answer = scapy.srp(packet, timeout=1, verbose=False)[0]

    clients = []
    for client in answer:
        client_info = {'IP': client[1].psrc, 'MAC': client[1].hwsrc}
        try:
            hostname = socket.gethostbyaddr(client[1].psrc)[0]
            client_info['Hostname'] = hostname
        except socket.herror:
            client_info['Hostname'] = 'Unknown'
        clients.append(client_info)
    result_queue.put(clients)

def display_results(results):
    print('IP' + ' ' * 25 + 'MAC' + ' ' * 25 + 'Hostname')
    print('-' * 80)

    for client in results:
        print(client['IP'] + '\t\t' + client['MAC'] + '\t\t' + client['Hostname'])

def main(cidr):
    result_queue = Queue()
    threads = []
    network = ipaddress.ip_network(cidr, strict=False)
    for ip in network.hosts():
        thread = threading.Thread(target=scan, args=(str(ip), result_queue))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    all_clients = []
    while not result_queue.empty():
        all_clients.extend(result_queue.get())
    display_results(all_clients)

if __name__ == '__main__':
    cidr = input('Enter your target CIDR: ')
    main(cidr)
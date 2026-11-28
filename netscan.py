from scapy.all import Ether, ARP, srp
import socket

## Only used for default conditions

def getIpRange():
    hostIp = socket.gethostbyname(socket.gethostname())
    for i in range(len(hostIp)-1, 0, -1):
        if hostIp[i] == '.':
            break
    subnet = hostIp[:i] + '.0/24'
    return subnet

def default(): 
    targetList = []
    packet = Ether(dst='ff:ff:ff:ff:ff:ff') / ARP(pdst=getIpRange())
    result = srp(packet, timeout=3)[0] # Credit: https://thepythoncode.com/article/building-network-scanner-using-scapy
    count = 0
    for s, r in result:
        targetList.append(r.psrc)
        print(f'Target {count}: {' '*10} {r.psrc}')
        count += 1
    return tuple(targetList)


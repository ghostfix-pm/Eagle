from scapy.all import Ether, ARP, srp
import socket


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
    result = srp(packet, timeout=3)[0] 
    count = 0
    for s, r in result:
        targetList.append(r.psrc)
        print(f'Target {count}: {' '*10} {r.psrc}')
        count += 1
    choices = input('Enter your targets (i.e. 0 1 2 ...) or "a" for all: ')
    if choices == "a":
        return tuple(targetList)
    else:
        choiceList = choices.split(' ')
        return tuple([targetList[int(i)] for i in choiceList])
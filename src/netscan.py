from scapy.all import Ether, ARP, srp
import socket


def getLocalIp():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def getIpRange():
    hostIp = getLocalIp()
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
    if result:
        for s, r in result:
            targetList.append(r.psrc)
            print(f'Target {count}: {' '*10} {r.psrc}')
            count += 1
        choices = input('\nEnter your targets (i.e. 0 1 2 ...) or "a" for all: ')
        if choices == "a":
            return tuple(targetList)
        else:
            choiceList = choices.split(' ')
            return tuple([targetList[int(i)] for i in choiceList])
    else:
        targetList.append(input('\nNo targets found. Please specify targets manually: '))
        return tuple(targetList)
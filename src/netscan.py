from scapy.all import Ether, ARP, srp
import socket, re


## Prevents the loopback address from being used as IP
def getLocalIp():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


def getIpRange():
    hostIp = getLocalIp()
    while not getLocalIp():
        hostIp = input('IP Loading Failed: Please provide your IP address: ')
        if re.match(r'(?:\d{1,3}\.){3}\d{1,3}', hostIp):
            break
        else:
            continue
    for i in range(len(hostIp)-1, 0, -1):
        if hostIp[i] == '.':
            break
    subnet = hostIp[:i] + '.0/24' ## <-- can be changed. Used for standard home networks as default.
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
        choices = input('\nEnter your targets (i.e. "0 1 2" ...) or "a" for all: ')
        if choices == "a":
            return tuple(targetList)
        else:
            choiceList = choices.split(' ')
            return tuple([targetList[int(i)] for i in choiceList])
    else:
        regex = (r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
        while True:
            choices = input('\nNo targets found. Please specify targets manually (i.e. "192.168.1.10 192.168.1.22" ...): ')
            if choices and re.match(regex, choices):
                targetList = re.findall(regex, choices)
                break
        return tuple(targetList)

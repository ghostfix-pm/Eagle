import netscan
import portscan

## Interact with portlist

def main(dict):
    ipList = None
    portList = None
    if dict:
        for k, v in dict.items():
            if 'address' in k:
                ipList = tuple(v)
            elif 'ports' in k:
                portList = tuple(v)

    if not ipList:
        ipList = netscan.default()

    return portscan.scan(ipList, portList)
   


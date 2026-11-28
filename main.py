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
        ipList = netscan.default() ## MAYBE PASS IN PORTLIST ?????????
    ## portscan.portScan(ipList, portList)


    ## CREATE PORT SCAN FILE AND PASS IN IP LIST AND PORT LIST


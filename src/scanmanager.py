from src.netscan import default
from src.portscan import scan
import datetime, os
from pathlib import Path

fileContent = f'# Eagle Scan: {datetime.datetime.now()}' 
content = ''

## Requires its own function due to diverse condition ranges.
def contentManager(ip, port, fileSave):
	global fileContent, content
	if ip:
		if fileSave:
			fileContent += f'\n\n---\n## {ip}:' + '\n---'
		else:
			content += '\n'+'-----'*3 + ip.center(1, '\n') + '-----'*3
	else:
		if fileSave:
			fileContent += f'\n> ACTIVE: {port}'
		else:
			content += f'\n--> ACTIVE: {port}'

def iterator(resultArray, fileSave):
	global content
	for result in resultArray:
		ip = result[0]
		contentManager(ip, None, fileSave)
		if len(result[1]) != 0: 
			for port in result[1]:
				contentManager(None, port, fileSave)
		else:
			content += '\nNone'
	if not fileSave:
		print(content)
		path = str(os.getcwd()) + '/' + str(datetime.datetime.now()) + '.md'
		while True:
			saveToFile = input(f'\nWould you like to save results to {path} ? y/n ')
			if saveToFile.lower() == 'y':
				iterator(resultArray, fileSave=True)
				open(path, 'w').write(fileContent)
				print(f'\nFile "{path}" created succesfully.')
				break
			elif saveToFile.lower() == 'n':
				break
			else:
				print('\n Please enter a valid argument: y/n ? ')
				continue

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
        ipList = default()
    try:
        timeout = dict['timeout']
    except KeyError:
        timeout = None

    iterator(scan(ipList, portList, timeout), fileSave=False)

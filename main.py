import netscan, portscan, datetime
from pathlib import Path

fileContent = f'# EAGLE RESULTS {datetime.datetime.now()}' 
content = f' EAGLE RESULTS '.center(10, '~')


def contentManager(ip, port, fileSave):
	if ip:
		if fileSave:
			fileContent = f'\n\n---## {ip}:' + '\n---'
		else:
			content = '\n'+'-----'*3 + '\n{ip}\n' + '-----'*3
	else:
		if fileSave:
			fileContent = f'\n> {port}'
		else:
			content = f'\n--> {port}'


def iterator(resultArray, fileSave):
	for result in resultArray:
		ip = result[0]
		contentManager(ip, None, fileSave)
		for port in result[1]:
			contentManager(None, port, fileSave)
	if not fileSave:
		print(content)
		path = str(Path.home() / f'Downloads/"{datetime.datetime.now()}"')
		saveToFile = input('Would you like to save results to "{path}" ? y/n')
		while True:
			if saveToFile.lower() == 'y':
				iterator(resultArray, fileSave=True)
				fileObj = open(path, 'w')
				fileObj.write(fileContent)
				fileObj.close()
				print(f'\nFile "{path}" created succesfully.') ## Try / Except ????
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
        ipList = netscan.default()
    iterator(portscan.scan(ipList, portList), fileSave=False)
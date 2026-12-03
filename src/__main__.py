import argparse, os, re, sys
from src.scanmanager import main as sm


def main():
	if os.geteuid() != 0:
		sys.exit('eagle must be run as root (try: sudo eagle ...)')
	argObj = argparse.ArgumentParser(description='A simple port scanner for educational purposes.' \
												'Visit [GITHUB PAGE URL HERE] for more information on usage')

	argObj.add_argument('-a', '--address', type=str, nargs='+', help='Specify network addresses (space separated)')
	argObj.add_argument('-p', '--ports', type=int, nargs='+', help='Specify ports to scan (space separated)')

	argObj.add_argument('-t', '--timeout', type=float, help='Set socket timeout in seconds (no default)')

	argObj.add_argument('-aF', '--address-file', type=str, help='Read network addresses from file -- See docs for usage')
	argObj.add_argument('-pF', '--ports-file', type=str, help='Read ports to scan from file -- See docs for usage')
	

	args = argObj.parse_args()
	dict = vars(args)
	print("""
⠀⣰⣄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣴⡾
⠀⠀⣿⡍⠛⠲⣶⣄⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣠⡴⠞⠉⣠⡞⠀⠀
⠀⠀⠘⣽⢷⣦⣌⣈⠋⡚⠿⣦⡀⠀⠀⣴⣶⡄⠀⠀⣠⡶⠚⠛⣙⣭⠠⣤⣶⣯⠆⠀⠀⠀
⠀⠀⠀⣼⣷⣀⠀⠀⠈⠀⠀⠀⢻⡇⠺⡿⠛⣿⡅⠀⢿⠀⠀⣼⠿⣫⣭⣠⣤⡶⠂⠀⠀⠀
⠀⠀⠀⠀⠉⠛⠿⣹⣾⠔⠃⠀⠈⠳⠾⠏⠀⠻⣷⡺⠋⠀⣤⣸⣷⣶⡾⠖⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠈⠒⠷⣿⡻⣞⣀⣄⣀⣀⡄⠀⠀⣠⣄⣸⡿⣾⣿⡽⡄⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠛⠟⠯⣽⢿⡿⠃⠀⢀⣿⡙⠑⠙⠛⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢰⣯⣦⣾⣿⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣼⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⣿⢩⡿⠘⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⣽⡃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
""")

	for i in range(3, 5):
		file = f'./{tuple(dict.values())[i]}'
		regIp = (r'(?:\d{1,3}\.){3}\d{1,3}|\d{1,5}')
		dict[tuple(dict.keys())[i]] = []

		if os.path.isfile(file):
			for line in open(file):
				for match in re.findall(regIp, line):
					try:
						dict[tuple(dict.keys())[i]].append(int(match))
					except ValueError:
						dict[tuple(dict.keys())[i]].append(match)

		## Changes dict values at i to None <-- otherwise would be saved as empty arrays
		if dict[tuple(dict.keys())[i]] == []:
			dict[tuple(dict.keys())[i]] = None

	delete = []

	## Cannot delete items from dict while iterating through it
	for k, v in dict.items():
		if v is None:
			delete.append(k)

	for k in delete:
		del dict[k]

	sm(dict)

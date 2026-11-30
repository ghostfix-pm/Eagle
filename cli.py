import argparse
import os
import main


## ADD JAVADOC STYLE COMMENTS

def cli():

	argObj = argparse.ArgumentParser(description='A simplistic port scanner for educational purposes.' \
												'Visit [GITHUB PAGE URL HERE] for more information on usage') ## Add more when complete

## Add options to argparse object for CLI

	argObj.add_argument('-a', '--address', type=str, nargs='+', help='Specify network addresses (space separated)')
	argObj.add_argument('-p', '--ports', type=int, nargs='+', help='Specify ports to scan (space separated)')

	argObj.add_argument('-aF', '--address-file', type=str, help='Read network addresses from file -- See docs for usage')
	argObj.add_argument('-pF', '--ports-file', type=str, help='Read ports to scan from file -- See docs for usage')
	
	args = argObj.parse_args()

	dict = vars(args)

	for i in range(2, 4):
		file = f'./{tuple(dict.values())[i]}'
		if os.path.isfile(file): 
			fileObj = open(file)
			dict[tuple(dict.keys())[i]] = [s.replace('\n', '') for s in fileObj.readlines()]
	try:
		fileObj.close()
	except:
		pass

	delete = []

	for k, v in dict.items():
		if v == None:
			delete.append(k)

	# Cannot delete items in the same loop
	for k in delete:
		del dict[k]

	print(main.main(dict))



cli()


## IF FILE SUPPLIED BUT DOES NOT EXIST GO AGAIN
import os
import sys

from app.commands import BUILTIN_COMMANDS


def exit(*args, **kwargs):
	'''
		The exit builtin is a special command that terminates the shell.
		It takes an optional numeric argument as the shell's exit status:
	'''
	# TASK: should read error codes and process them accordingly
	return True


def echo(content, *args, **kwargs):
	'''
		The echo builtin prints its arguments to stdout, with spaces between them, and a newline (\n) at the end.
	'''
	# print("args : ", args)
	# print("kwargs : ", kwargs)
	print(content)


def type(content, *args, **kwargs):
	'''
		The type builtin is used to determine how a command would be interpreted if it were used.
		It checks whether a command is a builtin, an executable file, or unrecognized
	'''

	if content in BUILTIN_COMMANDS:
		print(content + " is a shell builtin")
	else:
		exec_path = _search_for_excutable_PATH(content)
		if not exec_path:
			print(content + ": not found")
		else:
			print(content + " is " + exec_path)


def _search_for_excutable_PATH(cmd):

	# should i check if the cmd passed is absolute path to a executable file like(C:/dir/file.exe)

	'''
		1.	extract PATH from os
			1.1.	python shutil further drops down to check if path exist or not
					if not, goes to os.confstr("CS_PATH") and os.defpath
		2.	if path environment variables exist, make path_directories by file
		3.	on windows
			3.1.	add PATH_EXT to given cmd. get os.environ.get("PATH_EXT") and append all extenstions to cmd
		4.	check all path_dirs if cmd exist
			4.1.	cmd - should be a valid os path
			4.2.	cmd - should have executable permissions
			4.3.	cmd - should not be a directory
	'''

	def _access_check(cmd, mode=os.F_OK | os.X_OK):
		'''
			os.F_OK: Checks if the path exists. (Equivalent to os.path.exists())
			os.R_OK: Checks if the path is readable.
			os.W_OK: Checks if the path is writable.
			os.X_OK: Checks if the path is executable
		'''

		return (os.path.exists(cmd) and os.access(cmd, mode) and (not os.path.isdir(cmd)))

	path = os.environ.get("PATH")

	if not path:
		return None

	path_dir = path.split(os.pathsep)
	# print("path_dir : ", path_dir)

	if sys.platform == "win32":

		path_extns = os.environ.get("PATHEXT").split(os.pathsep)

		if any(cmd.lower().endswith(ext.lower()) for ext in path_extns):
			files = [cmd]
		else:
			files = [cmd + ext for ext in path_extns]

	else:
		files = [cmd]

	look_ups = set()

	for dirs in path_dir:
		norm_dir = os.path.normcase(dirs)
		if norm_dir not in look_ups:
			look_ups.add(norm_dir)

			for file in files:
				name = os.path.join(dirs, file)
				if _access_check(name):
					return name

	return None

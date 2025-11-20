import sys

from app.function import search_for_excutable_PATH, execute_subprocess

BUILTIN_COMMANDS = ["exit", "echo", "type"]


class SystemCommands:

	def __init__(self):
		self._cmd_list = {}
		self._register_cmds()

	def _register_cmds(self):

		self._register(Echo())
		self._register(Exit())
		self._register(Type(self))

	def _register(self, cmd_class_obj):
		self._cmd_list[cmd_class_obj.cmd_name()] = cmd_class_obj

	def execute_commands(self, cmd, args):
		if cmd not in self._cmd_list:
			# try running external command
			exec_path = search_for_excutable_PATH(cmd)
			if not exec_path:
				print(cmd + ": command not found")
			else:
				# run the found program
				args.insert(0, cmd)
				execute_subprocess(args)
		else:
			cmd_obj = self._cmd_list[cmd]
			cmd_obj.execute(args)


class BuiltIn:

	def cmd_name(self):
		pass

	def execute(self, args):
		print("need to be implemented by subclasses")
		pass


class Echo(BuiltIn):

	'''
		The echo builtin prints its arguments to stdout, with spaces between them, and a newline (\n) at the end.
	'''

	def __init__(self):
		pass

	def cmd_name(self):
		return "echo"

	def execute(self, args):
		print(" ".join(args))


class Exit(BuiltIn):

	'''
		The exit builtin is a special command that terminates the shell.
		It takes an optional numeric argument as the shell's exit status:
	'''

	def __init__(self):
		pass

	def cmd_name(self):
		return "exit"

	def execute(self, args):
		sys.exit(0)


class Type(BuiltIn):

	'''
		The type builtin is used to determine how a command would be interpreted if it were used.
		It checks whether a command is a builtin, an executable file, or unrecognized
	'''

	def __init__(self, system_cmds):
		self.system_cmds = system_cmds

	def cmd_name(self):
		return "type"

	def execute(self, args):
		check_value = " ".join(args)

		if check_value in self.system_cmds._cmd_list:
			print(f"{check_value} is a shell builtin")

		else:
			exec_path = search_for_excutable_PATH(check_value)
			if not exec_path:
				print(f"{check_value}: not found")
			else:
				print(f"{check_value} is {exec_path}")
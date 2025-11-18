from app.function import *


class BuiltIn:

	def __init__(self, command="", content=None):
		if len(command.split(" ")) > 1:
			# multiple keywords found
			# send error response
			pass
		self.command = command
		self.content = content if content else ""

	def __call__(self):
		return self._find_builtin_function()

	def _find_builtin_function(self):

		# TASK: creating some mapping between builtin commands are their executing functions, to reduce this if-else web
		try:
			if not self.command:
				pass		#	get to next line
			elif self.command == "exit":
				# do exit function
				return exit(self)

			elif self.command == "echo":
				# echo function
				echo(content=self.content)

			elif self.command == "type":
				type(self.content)

			else:		# default case ": command not found"
				print(self.command + ": command not found")

			return False
		except Exception as e:
			print(e)
			raise

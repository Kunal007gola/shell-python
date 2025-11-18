from app.commands import BUILTIN_COMMANDS


def exit(*args, **kwargs):
	# TASK: should read error codes and process them accordingly
	return True


def echo(content, *args, **kwargs):
	# print("args : ", args)
	# print("kwargs : ", kwargs)
	print(content)


def type(content, *args, **kwargs):

	if content in BUILTIN_COMMANDS:
		print(content + " is a shell builtin")
	else:
		print(content + ": not found")

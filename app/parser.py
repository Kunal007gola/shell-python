class UserInput:

	def __init__(self, stream=""):
		self.stream = stream

	def parse_user_input(self):

		current = ""
		tokens = []

		s_quote = d_quote = False

		if len(self.stream) == 0:
			return None

		i = 0
		while i < len(self.stream):

			ch = self.stream[i]
			# print("ch : ", ch)

			if not s_quote and not d_quote and ch == "\\":
				# escape next char (put literally)
				# if \ at the very end of the user input shell generally handles this as next line and keep taking input from user
				# excluding the check for being the last char
				current += self.stream[i + 1]
				# increment by 2 steps
				i += 1

			elif d_quote and ch == "\\":
				# double quotes open and current is \ then input should not be empty for current scenario, otherwise it indicates read input from next line in terminal
				# not checking for being last char
				if self.stream[i + 1] in ('"', '\\'):
				# if self.stream[i + 1] in ('"', '\\', '$', '`', '\n'):
					current += self.stream[i + 1]
					i += 1
				else:
					current += ch

			elif not d_quote and ch == "'":
				s_quote = not s_quote

			elif not s_quote and ch == '"':
				d_quote = not d_quote

			# elif s_quote or d_quote:
			# 	current += ch

			elif ch.isspace() and not (s_quote or d_quote):
				if current:
					tokens.append(current)
					current = ""

			else:		# single or double quoted chars add literally
				current += ch

			i += 1

		if current:
			tokens.append(current)

		# print(tokens)

		return tokens[0], tokens[1:]		# system cmd, args

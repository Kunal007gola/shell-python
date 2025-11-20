class UserInput:

	def __init__(self, stream=""):
		self.stream = stream

	def parse_user_input(self):

		current = ''
		stack = []
		args = []

		# print("length of stream = ", len(self.stream))

		if len(self.stream) == 0:
			return None

		i = 0
		while i < len(self.stream):

			ch = self.stream[i]

			# handle escape character i.e; put (\', \", \\) as it is 
			if stack and stack[-1] == "\\":

				current += ch
				stack.pop()
				i += 1
				continue

			if ch == "\\":		# put \\ in the string as well
				current += ch
				stack.append(ch)
				i += 1
				continue

			# handle single and double quotes
			if ch in ("'", '"'):
				current += ch
				if stack and stack[-1] == ch:
					stack.pop()
				else:
					stack.append(ch)

				i += 1
				continue

			if ch.isspace() and not stack:		# put chars only when encounter a space, but not when text encapsulated by quotes
				args.append(current)
				current = ""

				i += 1
				continue

			current += ch

			i += 1

		if current:
			args.append(current)

		# print("input divided :")
		# print(args)

		return args[0], args[1:]		# system cmd, args

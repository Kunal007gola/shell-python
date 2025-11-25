import os

from app.exceptions import MyShellException

class UserInput:

    '''
        Input line
           ↓
        Tokenization (quotes, comments)
           ↓
        Parsing (commands, operators, redirections)
           ↓
        Expansions:
           1. Brace
           2. Tilde
           3. Parameter
           4. Command substitution
           5. Arithmetic
           6. Process substitution
           7. Word splitting
           8. Filename globbing
           ↓
        Command Execution
    '''

    def __init__(self, stream=""):
        self.stream = stream

        self.pipe_tokens = []

        self.output_redirectors = (">", "1>", ">>", "1>>", "2>", "2>>")
        self.stdout_redirectors_mode = {
            ">": "w",
            "1>": "w",
            ">>": "a",
            "1>>": "a"
        }
        self.stderr_redirectors_mode = {
            "2>": "w",
            "2>>": "a"
        }

    def tokenize_user_input(self):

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
            #   current += ch

            elif ch.isspace() and not (s_quote or d_quote):
                if current:
                    tokens.append(current)
                    current = ""

            else:       # single or double quoted chars add literally
                current += ch

            i += 1

        if current:
            tokens.append(current)

        # print(tokens)

        return tokens        # system cmd, args

    def parse_std_redirection(self, args):
        if not any([True if char in self.output_redirectors else False for char in args]):
            return None, None

        def get_open_file(file_path, mode):
            if file_path and os.path.isdir(file_path):
                # print("need a file path, got a directory")
                raise MyShellException(f'{file_path}: is a directory')

            file = open(file_path, mode)
            return file

        # std_output/error to file
        try:
            for index, value in enumerate(args):
                if value in self.stdout_redirectors_mode:
                    file_path = args[index + 1]
                    stdout_file = get_open_file(file_path, self.stdout_redirectors_mode[value])
                    args[:] = args[: index]        # slice to remove all args after the '>', bcoz file name is already captured
                    # slicing coz assiging to original reference
                    return stdout_file, None

                elif value in self.stderr_redirectors_mode:
                    file_path = args[index + 1]
                    stderr_file = get_open_file(file_path, self.stderr_redirectors_mode[value])
                    args[:] = args[: index]        # slice to remove all args after the '>', bcoz file name is already captured

                    return None, stderr_file
        except IndexError:
            print("Syntax error")
            raise

    def parse_pipe(self):
        # if not self.pipe_tokens:
        #     return []

        prev = []
        final_cmds = []
        for token in self.pipe_tokens:
            if '|' == token:

                if prev:
                    final_cmds.append(prev)
                    prev = []
                else:
                    # wrong syntax (pipe cant be in begining)
                    pass
            else:
                prev.append(token)

        if prev:
            final_cmds.append(prev)

        return final_cmds

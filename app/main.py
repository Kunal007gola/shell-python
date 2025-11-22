import sys

from app.commands import SystemCommands
from app.parser import UserInput


class REPLShell:

    '''
        Read-Eval-Print Loop
        1.  Read: Display a prompt and wait for user input
        2.  Eval: Parse and execute the command
        3.  Print: Display the output or error message
        4.  Loop: Return to step 1 and wait for the next command

        This cycle continues indefinitely until the shell process is terminated.
    '''

    def __init__(self):

        self.parser = UserInput()
        self.cmd_excutor = SystemCommands()

    def run(self):

        try:

            while True:
                sys.stdout.write("$ ")

                command = input()

                # command.split(" ", 1)     # will atleast yield [''] empty string list of len=1

                command = command.strip()

                self.parser.stream = command
                tokens = self.parser.tokenize_user_input()

                if not tokens:
                    continue

                # print(tokens)
                # parse commands
                sys_cmd, args = tokens

                # parse redirections
                stdout_file = stderr_file = None
                if args:
                    stdout_file, stderr_file = self.parser.parse_std_redirection(args)

                sys_cmd = sys_cmd.lower()

                # print("sliced : ", args)

                self.cmd_excutor.execute_commands(sys_cmd, args, stdout_file=stdout_file, stderr_file=stderr_file)
        except (KeyboardInterrupt, EOFError):
            # "Capturing KeyboardInterrupt/EOFError : should clear any memory here if have to"
            # print(e)
            pass


if __name__ == "__main__":
    try:
        shell = REPLShell()
        shell.run()
    except SystemExit:
        # print("Exiting Shell...")
        pass

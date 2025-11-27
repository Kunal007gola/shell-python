import sys
import os

import readline

from app.commands import SystemCommands
from app.parser import UserInput
from app.mycompleter import MyShellCompleter
# from app.history import CommandsHistory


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

        self.input_completer = MyShellCompleter(self.cmd_excutor.cmd_list.keys(), self.cmd_excutor.external_cmds)
        self.history_file_path = os.environ.get("HISTFILE")
        # self.history = CommandsHistory()

        readline.set_completer(self.input_completer.auto_completer)

        # 1) Enable bash-style completion
        readline.parse_and_bind("tab: complete")

        # # 2) Ring bell on ambiguous completion attempt
        # readline.parse_and_bind("set bell-style audible")

        # # 3) Enable showing matches when TAB is pressed twice
        # readline.parse_and_bind("set show-all-if-ambiguous on")

        readline.parse_and_bind("\"\\C-p\": previous-history")
        readline.parse_and_bind("\"\\C-n\": next-history")

        if self.history_file_path:
            # print("found history file : ", self.history_file_path)
            try:
                readline.read_history_file(self.history_file_path)
            except OSError:
                pass

        # print("readline.get_history_length() : ", readline.get_history_length())

    def run(self):

        try:
            PROMPT = "$ "
            while True:
                # sys.stdout.write("$ ")

                command = input(PROMPT)

                # command.split(" ", 1)     # will atleast yield [''] empty string list of len=1

                command = command.strip()

                self.parser.stream = command
                tokens = self.parser.tokenize_user_input()

                if not tokens:
                    continue

                # print(tokens)
                all_commands = []

                if "|" in command:
                    # create multiple streams of cmds
                    self.parser.pipe_tokens = tokens
                    all_commands = self.parser.parse_pipe()

                    if sys.platform == "win32":
                        print("pipe/fork operations not fully supported on Windows.")
                        continue

                # print(all_commands)

                if all_commands:
                    self.cmd_excutor.execute_pipe_commnds(all_commands, self.parser)
                    continue

                cmd, args = tokens[0], tokens[1:]

                # parse redirections
                stdout_file = stderr_file = None
                if args:
                    stdout_file, stderr_file = self.parser.parse_std_redirection(args)

                cmd = cmd.lower()

                # print("cmd : ", cmd, ", sliced : ", args, ", stdout : ", bool(stdout_file), ", stderr : ", bool(stderr_file))

                self.cmd_excutor.execute_commands(cmd, args, stdout_file=stdout_file, stderr_file=stderr_file)
        except (KeyboardInterrupt, EOFError):
            # "Capturing KeyboardInterrupt/EOFError : should clear any memory here if have to"
            # print(e)
            pass
        finally:
            if self.history_file_path:
                # print("writing to history file")
                readline.write_history_file(self.history_file_path)


if __name__ == "__main__":
    try:
        shell = REPLShell()
        shell.run()
    except SystemExit:
        # print("Exiting Shell...")
        pass

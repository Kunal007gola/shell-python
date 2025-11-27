import os
import sys

import readline

from pathlib import Path

from app.function import search_for_excutable_PATH, execute_subprocess, get_os_executable_paths

from app.exceptions import MyShellException

BUILTIN_COMMANDS = ["exit", "echo", "type", "pwd", "cd"]


class SystemCommands:

    def __init__(self):
        self.cmd_list = {}
        self.external_cmds = []
        self._register_cmds()

    def _register_cmds(self):

        # create entry for defined commands to execute easily
        self._register(Echo())
        self._register(Exit())
        self._register(Type(self))
        self._register(PWD())
        self._register(ChangeDirectory())
        self._register(History())

        # get os_env_PATH commands
        self.external_cmds = get_os_executable_paths(drill_down_to_all=True, check_win_32=False)

    def _register(self, cmd_class_obj):
        self.cmd_list[cmd_class_obj.cmd_name()] = cmd_class_obj

    def execute_commands(self, cmd, args, stdout_file=None, stderr_file=None):

        try:

            if cmd not in self.cmd_list:
                # try running external command
                exec_path = search_for_excutable_PATH(cmd)
                if not exec_path:
                    print(cmd + ": command not found")
                else:
                    # run the found program, prepend the cmd for subprocess run list
                    args.insert(0, cmd)
                    execute_subprocess(args, stdout_file=stdout_file, stderr_file=stderr_file)
            else:
                cmd_obj = self.cmd_list[cmd]
                cmd_obj.execute(args, stdout_file=stdout_file)

        except MyShellException as e:       # to handle builtin command errors
            if stderr_file:
                stderr_file.write(e.message)
            else:
                print(e.message)
        except Exception as e:
            print(e)
            raise
        finally:
            if stdout_file:
                stdout_file.close()

            if stderr_file:
                stderr_file.close()

    def execute_pipe_commnds(self, commands, parser):

        rfd, wfd, prev_rfd = -1, -1, -1
        for i, command in enumerate(commands):

            # parse redirections
            cmd_name, args = command[0], command[1:]
            stdout_file = stderr_file = None
            if args:
                stdout_file, stderr_file = parser.parse_std_redirection(args)

            if i < len(commands) - 1:
                rfd, wfd = os.pipe()

            if os.fork() == 0:
                if i > 0:
                    os.dup2(prev_rfd, 0)
                    os.close(prev_rfd)

                if i < len(commands) - 1:
                    os.dup2(wfd, 1)
                    os.close(wfd)

                cmd_name = cmd_name.lower()
                try:
                    # self.execute_commands(cmd_name, args, stdout_file=stdout_file, stderr_file=stderr_file)
                    # some file descriptors are being closed by child process when using self.execute_commands()
                    # for some reason, i think it is bcoz of python's print() behaviour
                    if cmd_name in self.cmd_list:
                        cmd_obj = self.cmd_list[cmd_name]
                        cmd_obj.execute(args)
                    else:
                        os.execvp(cmd_name, [cmd_name] + args)

                    sys.exit(0)
                except Exception as e:
                    print(e)
                    sys.exit(1)

            if i > 0:
                os.close(prev_rfd)

            if i < len(commands) - 1:
                os.close(wfd)

            prev_rfd = rfd

        for _ in range(len(commands)):
            os.wait()


class BuiltIn:

    def cmd_name(self):
        pass

    def execute(self, args, stdout_file=None):
        print("need to be implemented by subclasses")
        pass

    def handle_output(self, output, stdout_file=None):
        if not stdout_file:
            print(output)
            # print("output : ", output)
        else:
            output += "\n"
            stdout_file.write(output)


class Echo(BuiltIn):

    '''
        The echo builtin prints its arguments to stdout, with spaces between them, and a newline (\n) at the end.
    '''

    def __init__(self):
        pass

    def cmd_name(self):
        return "echo"

    def execute(self, args, stdout_file=None):
        self.handle_output(" ".join(args), stdout_file)


class Exit(BuiltIn):

    '''
        The exit builtin is a special command that terminates the shell.
        It takes an optional numeric argument as the shell's exit status:
    '''

    def __init__(self):
        pass

    def cmd_name(self):
        return "exit"

    def execute(self, args, stdout_file=None):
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

    def execute(self, args, stdout_file=None):
        check_value = " ".join(args)

        output = ""
        if check_value in self.system_cmds.cmd_list:
            output = f"{check_value} is a shell builtin"

        else:
            exec_path = search_for_excutable_PATH(check_value)
            if not exec_path:
                raise MyShellException(f"{check_value}: not found")

            else:
                output = f"{check_value} is {exec_path}"

        self.handle_output(output, stdout_file)


class PWD(BuiltIn):

    '''
        os.getcwd() is implemented in CPython’s C source code, not in Python code

        It works in 2-ways:
            1.  Fast-way (logical path) (resolves symboling link) (depends on O.S.(kernel) how it was implemented)
            2.  Slow-way (physical path) (reverse path reconstruction)

        -   if dentry exist then resolve symbolic link (Linux uses "/proc/self/cwd" to resolve)
            otherwise use slow-way to trace back to parent-till-root

        Algorithm (slow-way):
            1.  Start from current directory .
            2. Call stat(".") to get its inode number
            3.  Move to parent directory (..)
            4.  Loop through parent:
                4.1.    read entries using readdir()
                4.2.    find the name whose inode matches the child
            5.  Prepend name to path string
            6.  Set current = parent
            7.  Repeat until reaching inode == root inode

        This is classical reverse path reconstruction.


        Kernel: (Only stores dentry/inode "pointers" for CWD, not strings)
            have data nodes for every process = stores pointers to inodes and dentries, not the full path
            each process keeps tracks of cwd a "dentry"(directory entry object)
    '''

    def __init__(self):
        pass

    def cmd_name(self):
        return "pwd"

    def execute(self, args, stdout_file=None):
        self.handle_output(os.getcwd(), stdout_file)


class ChangeDirectory(BuiltIn):

    def __init__(self):
        pass

    def cmd_name(self):
        return "cd"

    def execute(self, args, stdout_file=None):
        if not args:
            # do nothing
            return

        if len(args) > 1:
            MyShellException("cd: too many arguments")
            # raise Exception("A positional parameter cannot be found that accepts argument ", args[1:])
            return

        path = args[0]

        if path[0] in ('"', "'") and path[-1] in ('"', "'"):
            # print("quoted string")
            path = path[1:-1]

        if not path or path == "~":
            path = Path.home()
        else:
            path = Path(path)

        # handle directories with spaces in their name,
        #   1.  pass them with quotes
        #   2.  remoce quotes from both ends of string / find some other better way to pass spaced dirs

        # pathlib is much better and modern library for path handling cross-platform
        # such as /C:/User is should not be abs path in windows, but os.path.isabs() -> True, contrary pathlibs is_absolute() -> False

        # print("new path : ", path)

        if not os.path.exists(path):
            raise MyShellException(f"cd: {path}: No such file or directory")

        try:
            os.chdir(path)      # normalizes path itself '/' -> '\'
        except PermissionError:
            MyShellException("You do not have permission to access this directory")
            raise


class History(BuiltIn):

    def __init__(self):
        self.last_n_appended_items = 0

    def cmd_name(self):
        return "history"

    def execute(self, args, stdout_file=None):

        # print("readline.get_current_history_length() : ", readline.get_current_history_length())

        max_history_count = readline.get_current_history_length()
        start_idx = 0

        if len(args) == 2:
            history_file_path = args[-1]
            mode = args[0]
            if not isinstance(mode, str):
                # do proper handling
                pass

            if not os.path.exists(history_file_path) or not os.path.isfile(history_file_path):
                # handle if history file not exist
                pass

            if mode == '-r':
                readline.read_history_file(history_file_path)

            elif mode == '-w':
                readline.write_history_file(history_file_path)

            elif mode == '-a':
                now = max_history_count - self.last_n_appended_items
                readline.append_history_file(now, history_file_path)
                self.last_n_appended_items = now

            return

        elif args:
            n_commands_count = int(args[0])

            if n_commands_count < 0:
                self.handle_output("cannot print negative history", stdout_file)
                return None

            if max_history_count > n_commands_count:
                start_idx = max_history_count - n_commands_count

        for index in range(start_idx, max_history_count):
            cmd_history = readline.get_history_item(index + 1)

            self.handle_output(f"{index + 1:5d}  {cmd_history}", stdout_file)

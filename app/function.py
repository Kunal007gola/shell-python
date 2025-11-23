import os
import sys
import subprocess


# output and errors are handled but itself
def execute_subprocess(args, stdout_file=None, stderr_file=None):

    output = ""
    try:
        result = subprocess.run(args, check=True, capture_output=True, text=True)
        output = result.stdout
        if stdout_file:
            stdout_file.write(output)
            return
    except subprocess.CalledProcessError as e:
        output = e.stderr
        if e.stdout:
            if stdout_file:             # cat command (cat file_exist file_not_exist > file.txt) can give output and error both
                stdout_file.write(e.stdout)
            else:
                sys.stdout.write(e.stdout)
                if not e.stdout.endswith("\n"):
                    print()

        if stderr_file:
            stderr_file.write(e.stderr)
            return

    sys.stdout.write(output)
    if not output.endswith("\n"):
        print()         # to add newline for next prompt


def search_for_excutable_PATH(cmd):

    # should i check if the cmd passed is absolute path to a executable file like(C:/dir/file.exe)

    '''
        1.  extract PATH from os
            1.1.    python shutil further drops down to check if path exist or not
                    if not, goes to os.confstr("CS_PATH") and os.defpath
        2.  if path environment variables exist, make path_directories by file
        3.  on windows
            3.1.    add PATH_EXT to given cmd. get os.environ.get("PATH_EXT") and append all extenstions to cmd
        4.  check all path_dirs if cmd exist
            4.1.    cmd - should be a valid os path
            4.2.    cmd - should have executable permissions
            4.3.    cmd - should not be a directory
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


def get_os_executable_paths(drill_down_to_all=False, check_win_32=False):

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
    path_extns = []
    # print("path_dir : ", path_dir)

    if check_win_32 and sys.platform == "win32":
        path_extns = os.environ.get("PATHEXT").split(os.pathsep)

    external_paths = []

    for directory in path_dir:
        # norm_dir = os.path.normcase(directory)

        if not os.path.isdir(directory):
            continue

        if drill_down_to_all:
            for name in os.listdir(directory):
                file_path = os.path.join(directory, name)

                if os.path.isfile(file_path) and _access_check(file_path):
                    external_paths.append(name)


    # print("external_paths : ", len(external_paths))
    return external_paths

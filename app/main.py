import sys


def REPL():
    '''
        Read-Eval-Print Loop
        1.  Read: Display a prompt and wait for user input
        2.  Eval: Parse and execute the command
        3.  Print: Display the output or error message
        4.  Loop: Return to step 1 and wait for the next command

        This cycle continues indefinitely until the shell process is terminated.
    '''
    sys.stdout.write("$ ")

    command = input()

    sys.stdout.write(command + ": command not found")
    sys.stdout.write("\n")  # new line at the end of every loop


def main():
    # TODO: Uncomment the code below to pass the first stage
    # pass
    while True:
        REPL()


if __name__ == "__main__":
    main()

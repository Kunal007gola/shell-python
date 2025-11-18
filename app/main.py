import sys

from app.builtin import BuiltIn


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

    entire_line = command.split(" ", 1)     # will atleast yield [''] empty string list of len=1

    # print(entire_line)

    if len(entire_line) == 2:
        should_exit = BuiltIn(entire_line[0], entire_line[1])
    else:
        should_exit = BuiltIn(entire_line[0])

    repeat_or_not = should_exit()

    return repeat_or_not


def main():
    # TODO: Uncomment the code below to pass the first stage
    # pass
    while True:
        exit = REPL()
        if exit:
            break


if __name__ == "__main__":
    main()

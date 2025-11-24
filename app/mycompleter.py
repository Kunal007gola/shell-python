class MyShellCompleter:

    def __init__(self, cmd_list=[], external_commands=[]):
        self.builtin_cmds = cmd_list
        self._external_cmds = external_commands
        self.possible_matches = []

    def auto_completer(self, text, state):

        '''
            The completer function must have the signature:
            function(text: str, state: int) -> str | None

            | Parameter | Meaning                                                                        |
            | --------- | ------------------------------------------------------------------------------ |
            | `text`    | The fragment currently being completed (the "word" under the cursor).          |
            | `state`   | Indicates which completion is requested: 0 = first candidate, 1 = second, etc. |

            Return value:
            -   Return the nth matching completion for the given state.
            -   Return None when no more matches exist.

        '''

        if text.strip() == "":
            return None

        if state == 0:
            all_cmds = sorted(set(self._external_cmds + list(self.builtin_cmds)))
            self.possible_matches = [cmd for cmd in all_cmds if cmd.startswith(text)]

        try:
            # if (text == "ech"):
            #     print(" text : ", text, " state : ", state, " len : ", len(self.possible_matches) , " options : ", self.possible_matches)
                # print()
                # print("text : ", text)
                # print("state : ", state)
                # print("length of options : ", len(self.possible_matches))
                # print("options : ", self.possible_matches)

            if not self.possible_matches:
                print("\x07")           # sys.stdout.write() does not work as intended here
                return None

            # if len(self.possible_matches) == 1:
            #     return self.possible_matches[state] + " "

            return self.possible_matches[state] + " "
        except IndexError:
            return None

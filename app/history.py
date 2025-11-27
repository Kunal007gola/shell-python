import os


class CommandsHistory:

    def __init__(self):

        self.path = None

        path = os.environ.get("HISTFILE", None)
        if self.check_file(path):
            self.path = path

        self.history_store = []

        if self.path:
            # add file history to current history object
            self.read_history_from_file(self.path)

    def check_file(self, file_path):
        if not file_path:
            return None

        if not os.path.exists(self.path) or not os.path.isfile(self.path):
            print("history file path corrupt.")
            return None

        return True

    def read_history_from_file(self, file_path):

        if not self.check_file(file_path):
            return None

        with open(file_path, 'r') as file:
            for line in file.readlines():
                data = line.strip()
                self.history_store.append(data)

    def save_history_to_file(self, file_path):

        if not self.check_file(file_path):
            return None

        with open(file_path, 'w') as file:

            for line in self.history_store:
                file.write(line + "\n")
class MyShellException(Exception):

    def __init__(self, message="An unexpected custom error message"):
        self.message = message
        super().__init__(self.message)

    def __str__(self):
        return self.__class__.__name__ + ": " + self.message

class Problem(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def missing():
    return Problem(404, "not_found", "The requested resource is unavailable.")

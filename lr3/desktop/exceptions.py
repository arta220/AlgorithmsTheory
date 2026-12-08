# собственные исключения десктоп-приложения


class DesktopBaseException(Exception):
    pass


class RecordNotFoundError(DesktopBaseException):
    pass


class InvalidRecordDataError(DesktopBaseException):
    pass


class DatabaseUnavailableError(DesktopBaseException):
    pass
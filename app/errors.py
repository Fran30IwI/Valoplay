class AppError(Exception):
    """Error de negocio que se devuelve al cliente como JSON."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


class NotFound(AppError):
    def __init__(self, message="No encontrado"):
        super().__init__(message, 404)

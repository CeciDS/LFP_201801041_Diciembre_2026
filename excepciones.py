
class ErrorLFP(Exception):
    """Clase base de los errores del sistema."""


class ArchivoNoEncontrado(ErrorLFP):
    """La ruta indicada no existe o no se puede abrir."""


class FormatoInvalido(ErrorLFP):
    """Una línea no tiene la cantidad de campos esperada o un valor no es válido."""


class DatoFaltante(ErrorLFP):
    """Una línea tiene algún campo vacío."""
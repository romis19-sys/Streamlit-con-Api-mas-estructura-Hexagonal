class ErrorDominio(Exception):
    pass

class ApiCaidaError(ErrorDominio):
    pass

class DatosNoEncontradosError(ErrorDominio):
    pass

class CampaniaInvalidaError(ErrorDominio):
    pass

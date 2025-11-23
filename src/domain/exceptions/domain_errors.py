class DomainError(Exception):
    """Base class for domain exceptions"""
    pass

class ContentTooShortError(DomainError):
    """Raised when document content is insufficient"""
    pass

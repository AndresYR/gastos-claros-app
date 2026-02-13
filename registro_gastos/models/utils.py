from datetime import datetime, timezone


def get_utc_now() -> datetime:
    """
    Retorna la fecha/hora actual en UTC.

    Importante usar UTC para evitar problemas con zonas horarias.
    """
    return datetime.now(timezone.utc)

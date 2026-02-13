from datetime import UTC, date, datetime


def get_utc_now() -> datetime:
    """
    Retorna la fecha/hora actual en UTC.

    Importante usar UTC para evitar problemas con zonas horarias.
    """
    return datetime.now(UTC)


def get_utc_date() -> date:
    """Retorna la fecha actual en UTC (sin hora)"""
    return datetime.now(UTC).date()

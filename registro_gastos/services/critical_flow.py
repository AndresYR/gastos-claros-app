from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import date
from typing import Any, Callable, Protocol

from sqlalchemy import func
from sqlmodel import Session, select

from registro_gastos.models.categoria import Categoria
from registro_gastos.models.cuota import Cuota
from registro_gastos.models.gasto import Gasto
from registro_gastos.models.tarjeta import Tarjeta


class CriticalFlowError(ValueError):
    pass


class CriticalFlowPermissionError(PermissionError):
    pass


@dataclass(frozen=True)
class SignupPayload:
    nombre: str
    email: str
    password: str


@dataclass(frozen=True)
class SignupResult:
    access_token: str = ""
    refresh_token: str = ""
    needs_login: bool = True


class SupportsSignUp(Protocol):
    def sign_up(self, payload: dict[str, Any]) -> Any: ...


@dataclass(frozen=True)
class TarjetaPayload:
    nombre: str
    banco: str
    tipo: str
    usuario_id: str
    tarjeta_principal_id: int | None = None
    limite: float | None = None
    dia_cierre: int | None = None
    dia_vencimiento: int | None = None
    compartir_gastos: bool = False


@dataclass(frozen=True)
class GastoPayload:
    monto: float
    fecha: date
    descripcion: str | None
    forma_pago: str
    cantidad_cuotas: int
    usuario_id: str
    categoria_id: int
    tarjeta_id: int | None


@dataclass(frozen=True)
class MonthlyReportData:
    total_gastado: str
    cantidad_gastos: int
    por_categoria: list[list[str]]
    por_forma_pago: list[list[str]]
    por_tarjeta: list[list[str]]
    cuotas_pagadas_mes: int
    cuotas_pendientes: int


def validate_signup_form(form_data: dict[str, Any]) -> SignupPayload:
    nombre = str(form_data.get("nombre", "")).strip()
    email = str(form_data.get("email", "")).strip()
    password = str(form_data.get("password", "")).strip()

    if not nombre or not email or not password:
        raise CriticalFlowError("Nombre, email y contraseña son obligatorios")

    return SignupPayload(nombre=nombre, email=email, password=password)


def signup_with_client(
    auth_client: SupportsSignUp, payload: SignupPayload
) -> SignupResult:
    response = auth_client.sign_up(
        {
            "email": payload.email,
            "password": payload.password,
            "options": {"data": {"nombre": payload.nombre}},
        }
    )
    session = getattr(response, "session", None)
    if not session:
        return SignupResult(needs_login=True)

    return SignupResult(
        access_token=getattr(session, "access_token", "") or "",
        refresh_token=getattr(session, "refresh_token", "") or "",
        needs_login=False,
    )


def save_tarjeta(
    session: Session,
    payload: TarjetaPayload,
    tarjeta_id_editando: int | None = None,
) -> tuple[Tarjeta, str]:
    if tarjeta_id_editando is None:
        tarjeta = Tarjeta(**payload.__dict__)
        session.add(tarjeta)
        session.flush()
        session.commit()
        return tarjeta, "Tarjeta creada"

    tarjeta = session.get(Tarjeta, tarjeta_id_editando)
    if not tarjeta or tarjeta.usuario_id != payload.usuario_id:
        raise CriticalFlowPermissionError("Tarjeta no encontrada")

    tarjeta.nombre = payload.nombre
    tarjeta.banco = payload.banco
    tarjeta.tipo = payload.tipo
    tarjeta.tarjeta_principal_id = payload.tarjeta_principal_id
    tarjeta.limite = payload.limite
    tarjeta.dia_cierre = payload.dia_cierre
    tarjeta.dia_vencimiento = payload.dia_vencimiento
    tarjeta.compartir_gastos = payload.compartir_gastos

    session.add(tarjeta)
    session.flush()
    session.commit()
    return tarjeta, "Tarjeta actualizada"


def _add_months(base: date, months: int) -> date:
    month0 = (base.month - 1) + months
    year = base.year + (month0 // 12)
    month = (month0 % 12) + 1
    day = min(base.day, monthrange(year, month)[1])
    return date(year, month, day)


def sync_cuotas(session: Session, gasto: Gasto) -> None:
    existentes = session.exec(select(Cuota).where(Cuota.gasto_id == gasto.id)).all()
    existentes_por_numero = {c.numero_cuota: c for c in existentes}
    for cuota in existentes:
        session.delete(cuota)
    session.flush()

    monto_por_cuota = float(gasto.monto) / float(gasto.cantidad_cuotas)
    for numero in range(1, gasto.cantidad_cuotas + 1):
        anterior = existentes_por_numero.get(numero)
        session.add(
            Cuota(
                gasto_id=gasto.id,
                numero_cuota=numero,
                monto=monto_por_cuota,
                fecha_vencimiento=_add_months(gasto.fecha, numero - 1),
                pagada=bool(anterior.pagada) if anterior else False,
            )
        )


def save_gasto(
    session: Session,
    payload: GastoPayload,
    gasto_id_editando: int | None = None,
    can_edit: Callable[[str, Gasto], bool] | None = None,
) -> tuple[Gasto, str]:
    if payload.cantidad_cuotas < 1:
        raise CriticalFlowError("Cantidad de cuotas debe ser >= 1")
    if payload.forma_pago != "credito" and payload.cantidad_cuotas != 1:
        raise CriticalFlowError("Solo crédito puede ser en cuotas")
    if payload.forma_pago == "efectivo" and payload.tarjeta_id is not None:
        raise CriticalFlowError("Si es efectivo, tarjeta debe estar vacía")
    if payload.forma_pago in ("debito", "credito") and payload.tarjeta_id is None:
        raise CriticalFlowError("Si es débito/crédito, tarjeta es obligatoria")

    categoria = session.get(Categoria, payload.categoria_id)
    if not categoria or not (
        categoria.es_predefinida or categoria.usuario_id == payload.usuario_id
    ):
        raise CriticalFlowError("Categoría no válida")

    if payload.tarjeta_id is not None:
        tarjeta = session.get(Tarjeta, payload.tarjeta_id)
        if not tarjeta or tarjeta.usuario_id != payload.usuario_id:
            raise CriticalFlowError("Tarjeta no válida")
        if (payload.forma_pago == "debito" and tarjeta.tipo != "debito") or (
            payload.forma_pago == "credito" and tarjeta.tipo != "credito"
        ):
            raise CriticalFlowError(
                f"La tarjeta seleccionada no es {payload.forma_pago}"
            )

    if gasto_id_editando is None:
        gasto = Gasto(**payload.__dict__)
        session.add(gasto)
        session.flush()
        sync_cuotas(session, gasto)
        session.commit()
        return gasto, "Gasto creado"

    gasto = session.get(Gasto, gasto_id_editando)
    if not gasto or (can_edit and not can_edit(payload.usuario_id, gasto)):
        raise CriticalFlowPermissionError("No podés editar este gasto")

    gasto.monto = payload.monto
    gasto.fecha = payload.fecha
    gasto.descripcion = payload.descripcion
    gasto.forma_pago = payload.forma_pago
    gasto.cantidad_cuotas = payload.cantidad_cuotas
    gasto.categoria_id = payload.categoria_id
    gasto.tarjeta_id = payload.tarjeta_id
    session.add(gasto)
    sync_cuotas(session, gasto)
    session.commit()
    return gasto, "Gasto actualizado"


def build_monthly_report(
    session: Session,
    user_id: str,
    year: int,
    month: int,
    today: date | None = None,
) -> MonthlyReportData:
    start = date(year, month, 1)
    end = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)

    stats = session.exec(
        select(func.coalesce(func.sum(Gasto.monto), 0.0), func.count(Gasto.id)).where(
            (Gasto.usuario_id == user_id) & (Gasto.fecha >= start) & (Gasto.fecha < end)
        )
    ).one()
    total_mensual = float(stats[0])
    cantidad_gastos = int(stats[1])

    cat_rows = session.exec(
        select(
            Categoria.nombre,
            Categoria.icono,
            Categoria.color,
            func.sum(Gasto.monto).label("total"),
        )
        .join(Categoria, Categoria.id == Gasto.categoria_id)
        .where(
            (Gasto.usuario_id == user_id) & (Gasto.fecha >= start) & (Gasto.fecha < end)
        )
        .group_by(Categoria.nombre, Categoria.icono, Categoria.color)
        .order_by(func.sum(Gasto.monto).desc())
    ).all()
    por_categoria: list[list[str]] = []
    for nombre, icono, color, total_cat in cat_rows:
        total_cat_f = float(total_cat)
        percentage = (total_cat_f / total_mensual * 100) if total_mensual > 0 else 0
        por_categoria.append(
            [f"{icono} {nombre}", f"{total_cat_f:.2f}", f"{percentage:.1f}%", color]
        )

    fp_rows = session.exec(
        select(Gasto.forma_pago, func.sum(Gasto.monto).label("total"))
        .where(
            (Gasto.usuario_id == user_id) & (Gasto.fecha >= start) & (Gasto.fecha < end)
        )
        .group_by(Gasto.forma_pago)
        .order_by(func.sum(Gasto.monto).desc())
    ).all()
    por_forma_pago = [
        [str(forma_pago).capitalize(), f"{float(total_fp):.2f}"]
        for (forma_pago, total_fp) in fp_rows
    ]

    tarjeta_rows = session.exec(
        select(Tarjeta.nombre, Tarjeta.banco, func.sum(Gasto.monto).label("total"))
        .join(Tarjeta, Tarjeta.id == Gasto.tarjeta_id)
        .where(
            (Gasto.usuario_id == user_id)
            & (Gasto.tarjeta_id.is_not(None))
            & (Gasto.fecha >= start)
            & (Gasto.fecha < end)
        )
        .group_by(Tarjeta.nombre, Tarjeta.banco)
        .order_by(func.sum(Gasto.monto).desc())
    ).all()
    por_tarjeta = [
        [f"{nombre} ({banco})", f"{float(total_t):.2f}"]
        for (nombre, banco, total_t) in tarjeta_rows
    ]

    cuotas_pagadas = session.exec(
        select(func.count(Cuota.id))
        .join(Gasto, Gasto.id == Cuota.gasto_id)
        .where(
            (Gasto.usuario_id == user_id)
            & (func.extract("year", Cuota.fecha_vencimiento) == year)
            & (func.extract("month", Cuota.fecha_vencimiento) == month)
            & (Cuota.pagada == True)
        )
    ).one()
    cuotas_pendientes = session.exec(
        select(func.count(Cuota.id))
        .join(Gasto, Gasto.id == Cuota.gasto_id)
        .where(
            (Gasto.usuario_id == user_id)
            & (Cuota.fecha_vencimiento >= (today or date.today()))
            & (Cuota.pagada == False)
        )
    ).one()

    return MonthlyReportData(
        total_gastado=f"{total_mensual:.2f}",
        cantidad_gastos=cantidad_gastos,
        por_categoria=por_categoria,
        por_forma_pago=por_forma_pago,
        por_tarjeta=por_tarjeta,
        cuotas_pagadas_mes=int(cuotas_pagadas or 0),
        cuotas_pendientes=int(cuotas_pendientes or 0),
    )

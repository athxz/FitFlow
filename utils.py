"""Funções utilitárias: datas, CPF, e-mail e formatação."""
import calendar
import re
from datetime import date, datetime, timedelta

FMT_DT = "%Y-%m-%d %H:%M:%S"
FMT_D = "%Y-%m-%d"
_TZ_NAME = "America/Fortaleza"


def set_timezone(name):
    global _TZ_NAME
    _TZ_NAME = name


def now():
    """Data/hora atual (sem fuso embutido) no fuso configurado."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo(_TZ_NAME)).replace(tzinfo=None, microsecond=0)
    except Exception:
        return datetime.now().replace(microsecond=0)


def today():
    return now().date()


def to_dt_str(dt):
    return dt.strftime(FMT_DT)


def to_d_str(d):
    return d.strftime(FMT_D)


def parse_date(text):
    """Aceita AAAA-MM-DD (campo date do HTML). Retorna date ou None."""
    try:
        return datetime.strptime((text or "").strip(), FMT_D).date()
    except ValueError:
        return None


def parse_dt_local(text):
    """Aceita o formato do campo datetime-local (AAAA-MM-DDTHH:MM)."""
    text = (text or "").strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M", FMT_DT):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def add_months(d, n):
    m = d.month - 1 + n
    y = d.year + m // 12
    m = m % 12 + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def fim_assinatura(inicio, meses):
    """Último dia de vigência (inclusive)."""
    return add_months(inicio, meses) - timedelta(days=1)


def only_digits(s):
    return re.sub(r"\D", "", s or "")


def cpf_valido(cpf):
    c = only_digits(cpf)
    if len(c) != 11 or c == c[0] * 11:
        return False
    for i in (9, 10):
        soma = sum(int(c[k]) * (i + 1 - k) for k in range(i))
        if (soma * 10 % 11) % 10 != int(c[i]):
            return False
    return True


def email_valido(email):
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email or ""))


def format_cpf(cpf):
    c = only_digits(cpf)
    return f"{c[:3]}.{c[3:6]}.{c[6:9]}-{c[9:]}" if len(c) == 11 else (cpf or "")


def format_money(v):
    s = f"{float(v or 0):,.2f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def format_dt(s):
    try:
        return datetime.strptime(s, FMT_DT).strftime("%d/%m/%Y %H:%M")
    except (ValueError, TypeError):
        return s or ""


def format_d(s):
    try:
        return datetime.strptime(s[:10], FMT_D).strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return s or ""

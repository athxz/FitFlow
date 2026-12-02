"""Autenticação e autorização por perfil (RBAC) nas rotas."""
from functools import wraps

from flask import abort, flash, g, redirect, request, url_for


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            flash("Faça login para continuar.", "info")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def roles_required(*perfis):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if g.user["perfil"] not in perfis:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator

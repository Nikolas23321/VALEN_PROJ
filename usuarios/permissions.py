from django.core.exceptions import PermissionDenied

def usuario_editor(user):
    if user.is_superuser or user.groups.filter(name="Editores").exists():
        return True
    raise PermissionDenied
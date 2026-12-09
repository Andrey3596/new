import datetime
from rest_framework.permissions import BasePermission


class IsStaffOrAdmin(BasePermission):
    message = "Только сотрудники или администраторы могут изменять данные."
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        return hasattr(request.user, 'profile') and request.user.profile.role == 1

class TotpRequired(BasePermission):
    message = "Вы двойную аутентификацию не прошли"
    
    def has_permission(self, request, view):
        totp_timeout = request.session.get('totp_timeout')
        
        if not totp_timeout or totp_timeout < datetime.datetime.now().timestamp():
            return False
            
        return bool(request.user and request.session.get('totp_activated', False))
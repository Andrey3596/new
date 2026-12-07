import datetime
from rest_framework.permissions import BasePermission

class TotpRequired(BasePermission):
    message = "Вы двойную аутентификацию не прошли"
    
    def has_permission(self, request, view):
        totp_timeout = request.session.get('totp_timeout')
        
        if not totp_timeout or totp_timeout < datetime.datetime.now().timestamp():
            return False
            
        return bool(request.user and request.session.get('totp_activated', False))
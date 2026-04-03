from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Only admin users can access."""
    message = "Access denied. Admin role required."

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role == 'admin'
        )


class IsAnalystOrAdmin(BasePermission):
    """Analyst or Admin users can access."""
    message = "Access denied. Analyst or Admin role required."

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role in ['analyst', 'admin']
        )


class IsActiveUser(BasePermission):
    """User must be active."""
    message = "Your account is inactive."

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.status == 'active'
        )


class CanManageRecords(BasePermission):
    """
    Admins can do anything.
    Analysts can view and create.
    Viewers can only read (GET).
    """
    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.status != 'active':
            return False
        if request.user.role == 'admin':
            return True
        if request.user.role == 'analyst':
            # Analysts can read and create, but not update or delete
            return request.method in ['GET', 'HEAD', 'OPTIONS', 'POST']
        if request.user.role == 'viewer':
            # Viewers can only read
            return request.method in ['GET', 'HEAD', 'OPTIONS']
        return False

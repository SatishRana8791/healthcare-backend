from rest_framework import permissions


class IsCreatorOrReadOnly(permissions.BasePermission):
    """Allow authenticated reads on any record; restrict writes to its creator or staff."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.created_by == request.user or request.user.is_staff

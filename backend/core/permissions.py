from rest_framework import permissions

from .models import User


def is_admin_user(user):
	return bool(user and user.is_authenticated and user.role == User.Role.ADMIN)


class ProjectPermission(permissions.BasePermission):
	message = "Only ADMIN users can modify projects."

	def has_permission(self, request, view):
		if not request.user or not request.user.is_authenticated:
			return False

		if request.method in permissions.SAFE_METHODS:
			return True

		return is_admin_user(request.user)

	def has_object_permission(self, request, view, obj):
		if request.method in permissions.SAFE_METHODS:
			return is_admin_user(request.user) or obj.members.filter(pk=request.user.pk).exists()

		return is_admin_user(request.user)


class TaskPermission(permissions.BasePermission):
	message = "You do not have permission to access this task."

	def has_permission(self, request, view):
		if not request.user or not request.user.is_authenticated:
			return False

		if request.method in permissions.SAFE_METHODS:
			return True

		if request.method == "POST":
			return is_admin_user(request.user)

		if request.method in {"PUT", "PATCH"}:
			return True

		return is_admin_user(request.user)

	def has_object_permission(self, request, view, obj):
		if request.method in permissions.SAFE_METHODS:
			return is_admin_user(request.user) or obj.assigned_to_id == request.user.id

		if request.method in {"PUT", "PATCH"}:
			return is_admin_user(request.user) or obj.assigned_to_id == request.user.id

		return is_admin_user(request.user)
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Project, Task, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
	ordering = ("id",)
	list_display = ("id", "email", "name", "role", "is_staff", "is_active")
	search_fields = ("email", "name")

	fieldsets = (
		(None, {"fields": ("email", "password")}),
		("Personal info", {"fields": ("name", "role")}),
		(
			"Permissions",
			{
				"fields": (
					"is_active",
					"is_staff",
					"is_superuser",
					"groups",
					"user_permissions",
				)
			},
		),
		("Important dates", {"fields": ("last_login",)}),
	)

	add_fieldsets = (
		(
			None,
			{
				"classes": ("wide",),
				"fields": ("email", "name", "role", "password1", "password2"),
			},
		),
	)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
	list_display = ("id", "name", "created_by", "created_at")
	search_fields = ("name", "created_by__email", "created_by__name")
	filter_horizontal = ("members",)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
	list_display = ("id", "title", "project", "assigned_to", "status", "due_date")
	list_filter = ("status", "project")
	search_fields = ("title", "project__name", "assigned_to__email")

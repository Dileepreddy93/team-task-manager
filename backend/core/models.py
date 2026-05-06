from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
	class Role(models.TextChoices):
		ADMIN = "ADMIN", "Admin"
		MEMBER = "MEMBER", "Member"

	name = models.CharField(max_length=255)
	email = models.EmailField(unique=True)
	role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)
	is_active = models.BooleanField(default=True)
	is_staff = models.BooleanField(default=False)
	date_joined = models.DateTimeField(default=timezone.now)

	objects = UserManager()

	USERNAME_FIELD = "email"
	REQUIRED_FIELDS = ["name"]

	class Meta:
		ordering = ["id"]

	def __str__(self):
		return self.email


class Project(models.Model):
	name = models.CharField(max_length=255)
	description = models.TextField(blank=True)
	created_by = models.ForeignKey(
		User,
		on_delete=models.CASCADE,
		related_name="created_projects",
	)
	members = models.ManyToManyField(User, related_name="projects", blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-created_at", "id"]

	def clean(self):
		super().clean()
		if self.created_by_id and self.created_by.role != User.Role.ADMIN:
			raise ValidationError({"created_by": "Only ADMIN users can create projects."})

	def save(self, *args, **kwargs):
		self.full_clean()
		return super().save(*args, **kwargs)

	def __str__(self):
		return self.name


class Task(models.Model):
	class Status(models.TextChoices):
		PENDING = "PENDING", "Pending"
		IN_PROGRESS = "IN_PROGRESS", "In Progress"
		DONE = "DONE", "Done"

	title = models.CharField(max_length=255)
	description = models.TextField(blank=True)
	project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="tasks")
	assigned_to = models.ForeignKey(
		User,
		on_delete=models.PROTECT,
		related_name="assigned_tasks",
	)
	status = models.CharField(
		max_length=20,
		choices=Status.choices,
		default=Status.PENDING,
	)
	due_date = models.DateField()
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["due_date", "id"]

	def clean(self):
		super().clean()
		errors = {}

		if self.project_id is None:
			errors["project"] = "Task must belong to a project."

		if (
			self.assigned_to_id
			and self.project_id
			and not self.project.members.filter(pk=self.assigned_to_id).exists()
		):
			errors["assigned_to"] = "Assigned user must be a project member."

		if errors:
			raise ValidationError(errors)

	def save(self, *args, **kwargs):
		self.full_clean()
		return super().save(*args, **kwargs)

	def __str__(self):
		return self.title

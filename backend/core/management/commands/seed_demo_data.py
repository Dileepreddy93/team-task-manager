from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Project, Task, User


class Command(BaseCommand):
	help = "Create demo users, projects, and tasks for local development."

	def handle(self, *args, **options):
		admin = self._upsert_user(
			email="admin@teamtask.local",
			name="Demo Admin",
			password="AdminPass123!",
			role=User.Role.ADMIN,
			is_staff=True,
		)
		member = self._upsert_user(
			email="member@teamtask.local",
			name="Demo Member",
			password="MemberPass123!",
			role=User.Role.MEMBER,
		)
		collaborator = self._upsert_user(
			email="collaborator@teamtask.local",
			name="Demo Collaborator",
			password="MemberPass123!",
			role=User.Role.MEMBER,
		)

		project, _ = Project.objects.get_or_create(
			name="Launch Planning",
			defaults={
				"description": "Demo project for local testing.",
				"created_by": admin,
			},
		)
		project.description = "Demo project for local testing."
		project.created_by = admin
		project.save()
		project.members.set([member, collaborator])

		today = timezone.localdate()
		self._upsert_task(
			project=project,
			assigned_to=member,
			title="Finalize launch checklist",
			description="Review and finalize the release checklist.",
			status=Task.Status.IN_PROGRESS,
			due_date=today + timedelta(days=2),
		)
		self._upsert_task(
			project=project,
			assigned_to=collaborator,
			title="Publish campaign brief",
			description="Share the final campaign brief with stakeholders.",
			status=Task.Status.PENDING,
			due_date=today + timedelta(days=5),
		)

		self.stdout.write(self.style.SUCCESS("Demo data created successfully."))
		self.stdout.write("Admin login: admin@teamtask.local / AdminPass123!")
		self.stdout.write("Member login: member@teamtask.local / MemberPass123!")

	def _upsert_user(self, *, email, name, password, role, is_staff=False):
		user, _ = User.objects.get_or_create(email=email, defaults={"name": name})
		user.name = name
		user.role = role
		user.is_active = True
		user.is_staff = is_staff
		user.set_password(password)
		user.save()
		return user

	def _upsert_task(self, *, project, assigned_to, title, description, status, due_date):
		task, _ = Task.objects.get_or_create(
			project=project,
			title=title,
			defaults={
				"assigned_to": assigned_to,
				"description": description,
				"status": status,
				"due_date": due_date,
			},
		)
		task.description = description
		task.assigned_to = assigned_to
		task.status = status
		task.due_date = due_date
		task.save()
		return task
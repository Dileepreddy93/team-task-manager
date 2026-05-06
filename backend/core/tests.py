from datetime import date, timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from .models import Project, Task, User
from .permissions import ProjectPermission, TaskPermission
from .serializers import LoginSerializer, ProjectSerializer, SignupSerializer, TaskSerializer


class ProjectModelTests(TestCase):
	def test_member_cannot_create_project(self):
		member = User.objects.create_user(
			email="member@example.com",
			password="secret123",
			name="Member User",
		)

		with self.assertRaises(ValidationError):
			Project.objects.create(
				name="Internal Tools",
				description="Project should reject non-admin creator.",
				created_by=member,
			)

	def test_admin_can_create_project(self):
		admin = User.objects.create_user(
			email="admin@example.com",
			password="secret123",
			name="Admin User",
			role=User.Role.ADMIN,
		)

		project = Project.objects.create(
			name="Release Planning",
			description="Admin-created project.",
			created_by=admin,
		)

		self.assertEqual(project.created_by, admin)


class TaskModelTests(TestCase):
	def setUp(self):
		self.admin = User.objects.create_user(
			email="lead@example.com",
			password="secret123",
			name="Lead Admin",
			role=User.Role.ADMIN,
		)
		self.member = User.objects.create_user(
			email="member@example.com",
			password="secret123",
			name="Project Member",
		)
		self.other_member = User.objects.create_user(
			email="other@example.com",
			password="secret123",
			name="Outside Member",
		)
		self.project = Project.objects.create(
			name="Platform Revamp",
			description="Core platform work.",
			created_by=self.admin,
		)
		self.project.members.add(self.member)

	def test_task_requires_project_member_assignee(self):
		task = Task(
			title="Ship dashboard",
			description="Deliver first dashboard version.",
			project=self.project,
			assigned_to=self.other_member,
			due_date=date.today() + timedelta(days=7),
		)

		with self.assertRaises(ValidationError):
			task.full_clean()


class SerializerTests(TestCase):
	def setUp(self):
		self.factory = APIRequestFactory()
		self.admin = User.objects.create_user(
			email="admin@example.com",
			password="secret123",
			name="Admin User",
			role=User.Role.ADMIN,
		)
		self.member = User.objects.create_user(
			email="member@example.com",
			password="secret123",
			name="Member User",
		)
		self.outsider = User.objects.create_user(
			email="outsider@example.com",
			password="secret123",
			name="Outside User",
		)
		self.project = Project.objects.create(
			name="Roadmap",
			description="Planning work.",
			created_by=self.admin,
		)
		self.project.members.add(self.member)

	def test_signup_serializer_defaults_to_member_role(self):
		serializer = SignupSerializer(
			data={
				"name": "New User",
				"email": "NewUser@Example.com",
				"password": "secret123",
			}
		)

		self.assertTrue(serializer.is_valid(), serializer.errors)
		user = serializer.save()

		self.assertEqual(user.role, User.Role.MEMBER)
		self.assertNotEqual(user.password, "secret123")
		self.assertEqual(user.email, "newuser@example.com")

	def test_signup_serializer_blocks_public_admin_signup(self):
		serializer = SignupSerializer(
			data={
				"name": "Admin User",
				"email": "admin2@example.com",
				"password": "secret123",
				"role": User.Role.ADMIN,
			}
		)

		self.assertFalse(serializer.is_valid())
		self.assertIn("role", serializer.errors)

	def test_login_serializer_authenticates_valid_credentials(self):
		request = self.factory.post("/api/login/")
		serializer = LoginSerializer(
			data={"email": "admin@example.com", "password": "secret123"},
			context={"request": request},
		)

		self.assertTrue(serializer.is_valid(), serializer.errors)
		self.assertEqual(serializer.validated_data["user"], self.admin)

	def test_project_serializer_rejects_member_creator(self):
		request = self.factory.post("/api/projects/")
		request.user = self.member
		serializer = ProjectSerializer(
			data={
				"name": "Operations",
				"description": "Member should not create this.",
				"member_ids": [self.member.id],
			},
			context={"request": request},
		)

		self.assertFalse(serializer.is_valid())
		self.assertIn("non_field_errors", serializer.errors)

	def test_project_serializer_creates_project_for_admin(self):
		request = self.factory.post("/api/projects/")
		request.user = self.admin
		serializer = ProjectSerializer(
			data={
				"name": "Operations",
				"description": "Admin-created project.",
				"member_ids": [self.member.id],
			},
			context={"request": request},
		)

		self.assertTrue(serializer.is_valid(), serializer.errors)
		project = serializer.save()

		self.assertEqual(project.created_by, self.admin)
		self.assertEqual(list(project.members.all()), [self.member])

	def test_task_serializer_rejects_non_member_assignee(self):
		request = self.factory.post("/api/tasks/")
		request.user = self.admin
		serializer = TaskSerializer(
			data={
				"title": "Review roadmap",
				"description": "Validation should fail.",
				"project": self.project.id,
				"assigned_to": self.outsider.id,
				"status": Task.Status.PENDING,
				"due_date": str(date.today() + timedelta(days=2)),
			},
			context={"request": request},
		)

		self.assertFalse(serializer.is_valid())
		self.assertIn("assigned_to", serializer.errors)

	def test_project_serializer_blocks_removing_assigned_members(self):
		Task.objects.create(
			title="Protected assignment",
			description="Assigned member should remain on project.",
			project=self.project,
			assigned_to=self.member,
			due_date=date.today() + timedelta(days=2),
		)
		request = self.factory.patch(f"/api/projects/{self.project.id}/")
		request.user = self.admin
		serializer = ProjectSerializer(
			self.project,
			data={"member_ids": []},
			partial=True,
			context={"request": request},
		)

		self.assertFalse(serializer.is_valid())
		self.assertIn("member_ids", serializer.errors)
		self.assertEqual(
			serializer.errors["member_ids"][0],
			"User has assigned tasks. Reassign before removing.",
		)

	def test_task_serializer_blocks_member_assignment_changes(self):
		request = self.factory.patch("/api/tasks/1/")
		request.user = self.member
		task = Task.objects.create(
			title="Initial task",
			description="Member cannot reassign.",
			project=self.project,
			assigned_to=self.member,
			due_date=date.today() + timedelta(days=4),
		)
		serializer = TaskSerializer(
			task,
			data={"assigned_to": self.member.id},
			partial=True,
			context={"request": request},
		)

		self.assertFalse(serializer.is_valid())
		self.assertIn("non_field_errors", serializer.errors)

	def test_task_serializer_blocks_member_non_status_updates(self):
		request = self.factory.patch("/api/tasks/1/")
		request.user = self.member
		task = Task.objects.create(
			title="Existing task",
			description="Only status should change.",
			project=self.project,
			assigned_to=self.member,
			due_date=date.today() + timedelta(days=4),
		)
		serializer = TaskSerializer(
			task,
			data={"title": "Renamed"},
			partial=True,
			context={"request": request},
		)

		self.assertFalse(serializer.is_valid())
		self.assertIn("non_field_errors", serializer.errors)


class AuthApiTests(TestCase):
	def setUp(self):
		self.client = APIClient()
		self.user = User.objects.create_user(
			email="member@example.com",
			password="secret123",
			name="Member User",
		)

	def test_signup_endpoint_creates_user(self):
		response = self.client.post(
			reverse("signup"),
			{
				"name": "New User",
				"email": "new@example.com",
				"password": "secret123",
			},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		self.assertEqual(response.data["email"], "new@example.com")
		self.assertEqual(response.data["role"], User.Role.MEMBER)

	def test_login_endpoint_returns_jwt_tokens(self):
		response = self.client.post(
			reverse("login"),
			{"email": "member@example.com", "password": "secret123"},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertIn("access", response.data)
		self.assertNotIn("refresh", response.data)
		self.assertEqual(response.data["user"]["email"], self.user.email)
		self.assertIn(settings.AUTH_REFRESH_COOKIE_NAME, response.cookies)

	def test_invalid_login_returns_unauthorized(self):
		response = self.client.post(
			reverse("login"),
			{"email": "member@example.com", "password": "wrong-pass"},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
		self.assertEqual(response.data["detail"], "Invalid email or password.")

	def test_refresh_endpoint_uses_cookie(self):
		self.client.post(
			reverse("login"),
			{"email": "member@example.com", "password": "secret123"},
			format="json",
		)

		response = self.client.post(reverse("token-refresh"), format="json")

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertIn("access", response.data)

	def test_logout_clears_refresh_cookie(self):
		self.client.post(
			reverse("login"),
			{"email": "member@example.com", "password": "secret123"},
			format="json",
		)

		logout_response = self.client.post(reverse("logout"), format="json")
		refresh_response = self.client.post(reverse("token-refresh"), format="json")

		self.assertEqual(logout_response.status_code, status.HTTP_204_NO_CONTENT)
		self.assertEqual(refresh_response.status_code, status.HTTP_401_UNAUTHORIZED)

	def test_profile_endpoint_requires_jwt_authentication(self):
		response = self.client.get(reverse("profile"))

		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

	def test_profile_endpoint_returns_authenticated_user(self):
		login_response = self.client.post(
			reverse("login"),
			{"email": "member@example.com", "password": "secret123"},
			format="json",
		)
		access_token = login_response.data["access"]
		self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

		response = self.client.get(reverse("profile"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(response.data["email"], self.user.email)


class PermissionTests(TestCase):
	def setUp(self):
		self.factory = APIRequestFactory()
		self.view = APIView()
		self.admin = User.objects.create_user(
			email="admin@example.com",
			password="secret123",
			name="Admin User",
			role=User.Role.ADMIN,
		)
		self.member = User.objects.create_user(
			email="member@example.com",
			password="secret123",
			name="Member User",
		)
		self.other_member = User.objects.create_user(
			email="other@example.com",
			password="secret123",
			name="Other Member",
		)
		self.collaborator = User.objects.create_user(
			email="collab@example.com",
			password="secret123",
			name="Collaborator",
		)
		self.project = Project.objects.create(
			name="Permissions Project",
			description="Permission coverage.",
			created_by=self.admin,
		)
		self.project.members.add(self.member, self.collaborator)
		self.task = Task.objects.create(
			title="Review permissions",
			description="Permission checks.",
			project=self.project,
			assigned_to=self.member,
			due_date=date.today() + timedelta(days=3),
		)

	def test_project_permission_allows_admin_mutation(self):
		request = self.factory.post("/api/projects/")
		request.user = self.admin

		self.assertTrue(ProjectPermission().has_permission(request, self.view))

	def test_project_permission_denies_member_mutation(self):
		request = self.factory.post("/api/projects/")
		request.user = self.member

		self.assertFalse(ProjectPermission().has_permission(request, self.view))

	def test_project_permission_allows_member_read_for_membership(self):
		request = self.factory.get(f"/api/projects/{self.project.id}/")
		request.user = self.member

		permission = ProjectPermission()
		self.assertTrue(permission.has_permission(request, self.view))
		self.assertTrue(permission.has_object_permission(request, self.view, self.project))

	def test_project_permission_denies_outsider_read(self):
		request = self.factory.get(f"/api/projects/{self.project.id}/")
		request.user = self.other_member

		permission = ProjectPermission()
		self.assertTrue(permission.has_permission(request, self.view))
		self.assertFalse(permission.has_object_permission(request, self.view, self.project))

	def test_task_permission_allows_admin_create(self):
		request = self.factory.post("/api/tasks/")
		request.user = self.admin

		self.assertTrue(TaskPermission().has_permission(request, self.view))

	def test_task_permission_denies_member_create(self):
		request = self.factory.post("/api/tasks/")
		request.user = self.member

		self.assertFalse(TaskPermission().has_permission(request, self.view))

	def test_task_permission_allows_assigned_member_update(self):
		request = self.factory.patch(f"/api/tasks/{self.task.id}/")
		request.user = self.member

		permission = TaskPermission()
		self.assertTrue(permission.has_permission(request, self.view))
		self.assertTrue(permission.has_object_permission(request, self.view, self.task))

	def test_task_permission_denies_unassigned_member_update(self):
		request = self.factory.patch(f"/api/tasks/{self.task.id}/")
		request.user = self.other_member

		permission = TaskPermission()
		self.assertTrue(permission.has_permission(request, self.view))
		self.assertFalse(permission.has_object_permission(request, self.view, self.task))

	def test_task_permission_allows_assigned_member_read(self):
		request = self.factory.get(f"/api/tasks/{self.task.id}/")
		request.user = self.member

		permission = TaskPermission()
		self.assertTrue(permission.has_permission(request, self.view))
		self.assertTrue(permission.has_object_permission(request, self.view, self.task))

	def test_task_permission_denies_other_project_member_read(self):
		request = self.factory.get(f"/api/tasks/{self.task.id}/")
		request.user = self.collaborator

		permission = TaskPermission()
		self.assertTrue(permission.has_permission(request, self.view))
		self.assertFalse(permission.has_object_permission(request, self.view, self.task))


class ApiEndpointTests(TestCase):
	def setUp(self):
		self.admin = User.objects.create_user(
			email="admin@example.com",
			password="secret123",
			name="Admin User",
			role=User.Role.ADMIN,
		)
		self.member = User.objects.create_user(
			email="member@example.com",
			password="secret123",
			name="Member User",
		)
		self.collaborator = User.objects.create_user(
			email="collab@example.com",
			password="secret123",
			name="Collaborator User",
		)
		self.outsider = User.objects.create_user(
			email="outsider@example.com",
			password="secret123",
			name="Outsider User",
		)

		self.admin_client = APIClient()
		self.admin_client.force_authenticate(user=self.admin)
		self.member_client = APIClient()
		self.member_client.force_authenticate(user=self.member)
		self.collaborator_client = APIClient()
		self.collaborator_client.force_authenticate(user=self.collaborator)
		self.outsider_client = APIClient()
		self.outsider_client.force_authenticate(user=self.outsider)

		self.project = Project.objects.create(
			name="Delivery Platform",
			description="Shipping work.",
			created_by=self.admin,
		)
		self.project.members.add(self.member, self.collaborator)
		self.other_project = Project.objects.create(
			name="Secret Project",
			description="Private work.",
			created_by=self.admin,
		)
		self.other_project.members.add(self.outsider)
		self.todo_task = Task.objects.create(
			title="Prepare sprint",
			description="Organize current sprint.",
			project=self.project,
			assigned_to=self.member,
			status=Task.Status.PENDING,
			due_date=date.today() + timedelta(days=2),
		)
		self.member_done_task = Task.objects.create(
			title="Member complete",
			description="Completed by member.",
			project=self.project,
			assigned_to=self.member,
			status=Task.Status.DONE,
			due_date=date.today() - timedelta(days=1),
		)
		self.collaborator_task = Task.objects.create(
			title="Close checklist",
			description="Finalize done items.",
			project=self.project,
			assigned_to=self.collaborator,
			status=Task.Status.DONE,
			due_date=date.today() - timedelta(days=1),
		)
		self.overdue_task = Task.objects.create(
			title="Missed follow-up",
			description="Late task.",
			project=self.project,
			assigned_to=self.member,
			status=Task.Status.IN_PROGRESS,
			due_date=date.today() - timedelta(days=3),
		)

	def test_admin_can_create_project_via_api(self):
		response = self.admin_client.post(
			reverse("project-list"),
			{
				"name": "New Platform",
				"description": "Admin created.",
				"member_ids": [self.member.id],
			},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		self.assertEqual(response.data["name"], "New Platform")

	def test_member_cannot_create_project_via_api(self):
		response = self.member_client.post(
			reverse("project-list"),
			{"name": "Blocked Project", "description": "Should fail."},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

	def test_member_list_projects_is_scoped_to_membership(self):
		response = self.member_client.get(reverse("project-list"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(len(response.data), 1)
		self.assertEqual(response.data[0]["id"], self.project.id)

	def test_outsider_cannot_access_project_detail(self):
		response = self.outsider_client.get(reverse("project-detail", args=[self.project.id]))

		self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

	def test_admin_can_create_task_via_api(self):
		response = self.admin_client.post(
			reverse("task-list"),
			{
				"title": "Assign release",
				"description": "Create release task.",
				"project": self.project.id,
				"assigned_to": self.member.id,
				"status": Task.Status.PENDING,
				"due_date": str(date.today() + timedelta(days=5)),
			},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		self.assertEqual(response.data["assigned_to"], self.member.id)

	def test_member_cannot_create_task_via_api(self):
		response = self.member_client.post(
			reverse("task-list"),
			{
				"title": "Blocked task",
				"description": "Should fail.",
				"project": self.project.id,
				"assigned_to": self.member.id,
				"status": Task.Status.PENDING,
				"due_date": str(date.today() + timedelta(days=5)),
			},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

	def test_member_can_patch_own_task_status(self):
		response = self.member_client.patch(
			reverse("task-detail", args=[self.todo_task.id]),
			{"status": Task.Status.DONE},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.todo_task.refresh_from_db()
		self.assertEqual(self.todo_task.status, Task.Status.DONE)

	def test_project_member_cannot_access_task_not_assigned_to_them(self):
		response = self.member_client.patch(
			reverse("task-detail", args=[self.collaborator_task.id]),
			{"status": Task.Status.IN_PROGRESS},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

	def test_project_member_cannot_patch_non_status_fields(self):
		response = self.member_client.patch(
			reverse("task-detail", args=[self.todo_task.id]),
			{"title": "Renamed by member"},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

	def test_member_task_list_is_scoped_to_assigned_tasks(self):
		response = self.member_client.get(reverse("task-list"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		task_ids = {item["id"] for item in response.data}
		self.assertEqual(task_ids, {self.todo_task.id, self.member_done_task.id, self.overdue_task.id})
		self.assertNotIn(self.collaborator_task.id, task_ids)

	def test_admin_task_list_returns_all_tasks(self):
		response = self.admin_client.get(reverse("task-list"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(len(response.data), 4)

	def test_task_list_supports_status_filter(self):
		response = self.member_client.get(reverse("task-list"), {"status": Task.Status.DONE})

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(len(response.data), 1)
		self.assertEqual(response.data[0]["id"], self.member_done_task.id)

	def test_task_list_supports_search(self):
		response = self.member_client.get(reverse("task-list"), {"search": "follow-up"})

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(len(response.data), 1)
		self.assertEqual(response.data[0]["id"], self.overdue_task.id)

	def test_dashboard_returns_summary_counts(self):
		response = self.member_client.get(reverse("dashboard"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(response.data["total_tasks"], 3)
		self.assertEqual(response.data["completed_tasks"], 1)
		self.assertEqual(response.data["overdue_tasks"], 1)

	def test_admin_dashboard_returns_all_task_counts(self):
		response = self.admin_client.get(reverse("dashboard"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(response.data["total_tasks"], 4)
		self.assertEqual(response.data["completed_tasks"], 2)
		self.assertEqual(response.data["overdue_tasks"], 1)

	def test_member_cannot_read_other_users_task_detail(self):
		response = self.member_client.get(reverse("task-detail", args=[self.collaborator_task.id]))

		self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

	def test_project_update_blocks_removing_members_with_assigned_tasks(self):
		response = self.admin_client.patch(
			reverse("project-detail", args=[self.project.id]),
			{"member_ids": [self.collaborator.id]},
			format="json",
		)

		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		self.assertIn("member_ids", response.data)
		self.assertEqual(
			response.data["member_ids"][0],
			"User has assigned tasks. Reassign before removing.",
		)

	def test_task_list_requires_authentication(self):
		response = APIClient().get(reverse("task-list"))

		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

	def test_project_response_does_not_expose_member_emails(self):
		response = self.member_client.get(reverse("project-list"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertNotIn("email", response.data[0]["members"][0])

	def test_task_response_does_not_expose_assignee_emails(self):
		response = self.member_client.get(reverse("task-list"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertNotIn("email", response.data[0]["assigned_to_details"])

	def test_users_endpoint_returns_authenticated_user_summaries(self):
		response = self.admin_client.get(reverse("user-list"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		emails = {item["email"] for item in response.data}
		self.assertIn(self.member.email, emails)
		self.assertIn(self.collaborator.email, emails)

	def test_member_users_endpoint_is_scoped_to_self(self):
		response = self.member_client.get(reverse("user-list"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(len(response.data), 1)
		self.assertEqual(response.data[0]["email"], self.member.email)

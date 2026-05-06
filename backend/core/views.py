from django.db.models import Q
from django.conf import settings
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Project, Task
from .permissions import ProjectPermission, TaskPermission, is_admin_user
from .serializers import (
	LoginSerializer,
	ProjectSerializer,
	SignupSerializer,
	TaskSerializer,
	UserSummarySerializer,
)


def set_refresh_cookie(response, refresh_token):
	response.set_cookie(
		settings.AUTH_REFRESH_COOKIE_NAME,
		str(refresh_token),
		httponly=True,
		secure=settings.AUTH_REFRESH_COOKIE_SECURE,
		samesite=settings.AUTH_REFRESH_COOKIE_SAMESITE,
		path=settings.AUTH_REFRESH_COOKIE_PATH,
		max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()),
	)


def clear_refresh_cookie(response):
	response.delete_cookie(
		settings.AUTH_REFRESH_COOKIE_NAME,
		path=settings.AUTH_REFRESH_COOKIE_PATH,
		samesite=settings.AUTH_REFRESH_COOKIE_SAMESITE,
	)


def get_visible_tasks_queryset(user):
	queryset = Task.objects.select_related("project", "assigned_to")
	# Members are limited to work explicitly assigned to them.
	if is_admin_user(user):
		return queryset
	return queryset.filter(assigned_to=user)


class HealthCheckView(APIView):
	permission_classes = [permissions.AllowAny]

	def get(self, request, *args, **kwargs):
		return Response({"status": "ok"}, status=status.HTTP_200_OK)


class SignupView(generics.CreateAPIView):
	serializer_class = SignupSerializer
	permission_classes = [permissions.AllowAny]


class LoginView(APIView):
	permission_classes = [permissions.AllowAny]

	def post(self, request, *args, **kwargs):
		serializer = LoginSerializer(data=request.data, context={"request": request})
		serializer.is_valid(raise_exception=True)
		user = serializer.validated_data["user"]
		refresh = RefreshToken.for_user(user)

		response = Response(
			{
				"access": str(refresh.access_token),
				"user": UserSummarySerializer(user).data,
			},
			status=status.HTTP_200_OK,
		)
		set_refresh_cookie(response, refresh)
		return response


class TokenRefreshView(APIView):
	permission_classes = [permissions.AllowAny]

	def post(self, request, *args, **kwargs):
		refresh_token = request.COOKIES.get(settings.AUTH_REFRESH_COOKIE_NAME)
		if not refresh_token:
			raise AuthenticationFailed("Refresh token missing.")

		try:
			refresh = RefreshToken(refresh_token)
		except TokenError as error:
			raise AuthenticationFailed("Refresh token invalid.") from error

		return Response({"access": str(refresh.access_token)}, status=status.HTTP_200_OK)


class LogoutView(APIView):
	permission_classes = [permissions.AllowAny]

	def post(self, request, *args, **kwargs):
		response = Response(status=status.HTTP_204_NO_CONTENT)
		clear_refresh_cookie(response)
		return response


class ProfileView(APIView):
	permission_classes = [permissions.IsAuthenticated]

	def get(self, request, *args, **kwargs):
		return Response(UserSummarySerializer(request.user).data, status=status.HTTP_200_OK)


class UserListView(generics.ListAPIView):
	serializer_class = UserSummarySerializer
	permission_classes = [permissions.IsAuthenticated]

	def get_queryset(self):
		queryset = self.request.user.__class__.objects.order_by("name", "id")
		if is_admin_user(self.request.user):
			return queryset
		return queryset.filter(pk=self.request.user.pk)


class ProjectListCreateView(generics.ListCreateAPIView):
	serializer_class = ProjectSerializer
	permission_classes = [ProjectPermission]

	def get_queryset(self):
		queryset = Project.objects.select_related("created_by").prefetch_related("members")
		if is_admin_user(self.request.user):
			return queryset
		return queryset.filter(members=self.request.user).distinct()


class ProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
	serializer_class = ProjectSerializer
	permission_classes = [ProjectPermission]

	def get_queryset(self):
		queryset = Project.objects.select_related("created_by").prefetch_related("members")
		if is_admin_user(self.request.user):
			return queryset
		return queryset.filter(members=self.request.user).distinct()


class TaskListCreateView(generics.ListCreateAPIView):
	serializer_class = TaskSerializer
	permission_classes = [TaskPermission]

	def get_queryset(self):
		queryset = get_visible_tasks_queryset(self.request.user)

		status_filter = self.request.query_params.get("status")
		if status_filter:
			queryset = queryset.filter(status=status_filter)

		project_id = self.request.query_params.get("project")
		if project_id:
			queryset = queryset.filter(project_id=project_id)

		search_term = self.request.query_params.get("search")
		if search_term:
			queryset = queryset.filter(
				Q(title__icontains=search_term)
				| Q(description__icontains=search_term)
				| Q(project__name__icontains=search_term)
			)

		return queryset


class TaskDetailView(generics.RetrieveUpdateAPIView):
	serializer_class = TaskSerializer
	permission_classes = [TaskPermission]

	def get_queryset(self):
		return get_visible_tasks_queryset(self.request.user)


class DashboardView(APIView):
	permission_classes = [permissions.IsAuthenticated]

	def get(self, request, *args, **kwargs):
		queryset = get_visible_tasks_queryset(request.user)

		today = timezone.localdate()
		return Response(
			{
				"total_tasks": queryset.count(),
				"completed_tasks": queryset.filter(status=Task.Status.DONE).count(),
				"overdue_tasks": queryset.filter(due_date__lt=today)
				.exclude(status=Task.Status.DONE)
				.count(),
			},
			status=status.HTTP_200_OK,
		)

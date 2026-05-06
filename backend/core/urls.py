from django.urls import path

from .views import (
	DashboardView,
	HealthCheckView,
	LoginView,
	LogoutView,
	ProfileView,
	ProjectDetailView,
	ProjectListCreateView,
	SignupView,
	TokenRefreshView,
	TaskDetailView,
	TaskListCreateView,
	UserListView,
)


urlpatterns = [
	path("health/", HealthCheckView.as_view(), name="health-check"),
	path("signup/", SignupView.as_view(), name="signup"),
	path("login/", LoginView.as_view(), name="login"),
	path("logout/", LogoutView.as_view(), name="logout"),
	path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
	path("profile/", ProfileView.as_view(), name="profile"),
	path("users/", UserListView.as_view(), name="user-list"),
	path("projects/", ProjectListCreateView.as_view(), name="project-list"),
	path("projects/<int:pk>/", ProjectDetailView.as_view(), name="project-detail"),
	path("tasks/", TaskListCreateView.as_view(), name="task-list"),
	path("tasks/<int:pk>/", TaskDetailView.as_view(), name="task-detail"),
	path("dashboard/", DashboardView.as_view(), name="dashboard"),
]
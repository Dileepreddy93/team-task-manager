from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed
from rest_framework import serializers

from .models import Project, Task, User


class PublicUserSerializer(serializers.ModelSerializer):
	class Meta:
		model = User
		fields = ["id", "name", "role"]


class UserSummarySerializer(serializers.ModelSerializer):
	class Meta:
		model = User
		fields = ["id", "name", "email", "role"]


class SignupSerializer(serializers.ModelSerializer):
	password = serializers.CharField(write_only=True, min_length=8)

	class Meta:
		model = User
		fields = ["id", "name", "email", "password", "role"]
		read_only_fields = ["id"]
		extra_kwargs = {
			"role": {"required": False},
		}

	def validate_email(self, value):
		return value.lower()

	def validate_role(self, value):
		request = self.context.get("request")
		is_admin_request = bool(
			request
			and getattr(request, "user", None)
			and request.user.is_authenticated
			and request.user.role == User.Role.ADMIN
		)

		if value == User.Role.ADMIN and not is_admin_request:
			raise serializers.ValidationError("Only authenticated admins can create ADMIN users.")

		return value

	def create(self, validated_data):
		password = validated_data.pop("password")
		validated_data.setdefault("role", User.Role.MEMBER)
		return User.objects.create_user(password=password, **validated_data)


class LoginSerializer(serializers.Serializer):
	email = serializers.EmailField()
	password = serializers.CharField(write_only=True, trim_whitespace=False)

	def validate(self, attrs):
		email = attrs.get("email", "").lower()
		password = attrs.get("password")
		request = self.context.get("request")
		user = authenticate(request=request, username=email, password=password)

		if not user:
			raise AuthenticationFailed("Invalid email or password.")

		if not user.is_active:
			raise AuthenticationFailed("User account is disabled.")

		attrs["user"] = user
		attrs["email"] = email
		return attrs


class ProjectSerializer(serializers.ModelSerializer):
	created_by = PublicUserSerializer(read_only=True)
	members = PublicUserSerializer(many=True, read_only=True)
	member_ids = serializers.PrimaryKeyRelatedField(
		source="members",
		many=True,
		queryset=User.objects.all(),
		required=False,
		write_only=True,
	)

	class Meta:
		model = Project
		fields = [
			"id",
			"name",
			"description",
			"created_by",
			"members",
			"member_ids",
			"created_at",
		]
		read_only_fields = ["id", "created_by", "created_at", "members"]

	def validate(self, attrs):
		request = self.context.get("request")
		if (
			self.instance is None
			and request
			and getattr(request, "user", None)
			and request.user.is_authenticated
			and request.user.role != User.Role.ADMIN
		):
			raise serializers.ValidationError("Only ADMIN users can create projects.")

		if self.instance is not None and "members" in attrs:
			member_ids = {member.id for member in attrs["members"]}
			assigned_user_ids = set(self.instance.tasks.values_list("assigned_to_id", flat=True))
			missing_assignees = assigned_user_ids - member_ids

			if missing_assignees:
				raise serializers.ValidationError(
					{"member_ids": ["User has assigned tasks. Reassign before removing."]}
				)

		return attrs

	def create(self, validated_data):
		members = validated_data.pop("members", [])
		request = self.context.get("request")
		if request and getattr(request, "user", None) and request.user.is_authenticated:
			validated_data["created_by"] = request.user

		project = Project.objects.create(**validated_data)
		if members:
			project.members.set(members)
		return project

	def update(self, instance, validated_data):
		members = validated_data.pop("members", None)
		for attr, value in validated_data.items():
			setattr(instance, attr, value)
		instance.save()

		if members is not None:
			instance.members.set(members)

		return instance


class ProjectSummarySerializer(serializers.ModelSerializer):
	class Meta:
		model = Project
		fields = ["id", "name"]


class TaskSerializer(serializers.ModelSerializer):
	assigned_to_details = PublicUserSerializer(source="assigned_to", read_only=True)
	project_details = ProjectSummarySerializer(source="project", read_only=True)

	class Meta:
		model = Task
		fields = [
			"id",
			"title",
			"description",
			"project",
			"project_details",
			"assigned_to",
			"assigned_to_details",
			"status",
			"due_date",
			"created_at",
		]
		read_only_fields = ["id", "created_at", "project_details", "assigned_to_details"]

	def validate(self, attrs):
		request = self.context.get("request")
		request_method = getattr(request, "method", "").upper()
		project = attrs.get("project", getattr(self.instance, "project", None))
		assigned_to = attrs.get("assigned_to", getattr(self.instance, "assigned_to", None))

		if project is None:
			raise serializers.ValidationError({"project": "Task must belong to a project."})

		if assigned_to and not project.members.filter(pk=assigned_to.pk).exists():
			raise serializers.ValidationError(
				{"assigned_to": "Assigned user must be a project member."}
			)

		if (
			request
			and getattr(request, "user", None)
			and request.user.is_authenticated
			and request.user.role != User.Role.ADMIN
			and "assigned_to" in attrs
		):
			raise serializers.ValidationError("Only ADMIN users can assign tasks.")

		if (
			request
			and getattr(request, "user", None)
			and request.user.is_authenticated
			and request.user.role != User.Role.ADMIN
			and self.instance is not None
			and request_method in {"PUT", "PATCH"}
		):
			disallowed_fields = set(attrs.keys()) - {"status"}
			if disallowed_fields:
				raise serializers.ValidationError(
					"Members can only update the status of their assigned tasks."
				)

		return attrs
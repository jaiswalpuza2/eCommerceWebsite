from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=True, validators=[validate_password]
    )
    confirm_password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ("email", "full_name", "password", "confirm_password")

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        return User.objects.create_user(**validated_data)


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "full_name", "phone", "address", "date_joined", "is_staff", "is_active")
        read_only_fields = ("id", "email", "date_joined")


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Extends the default JWT serializer to:
    1. Embed is_staff + is_superuser as custom JWT claims inside the token itself.
    2. Return a 'user' object in the login response body for immediate use by the frontend.
    """

    @classmethod
    def get_token(cls, user):
        """Embed role claims directly into the JWT payload."""
        token = super().get_token(user)
        token["email"] = user.email
        token["full_name"] = user.full_name or ""
        token["is_staff"] = user.is_staff
        token["is_superuser"] = user.is_superuser
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        # Also include a plain 'user' dict in the response body so the
        # frontend can read role info without decoding the JWT.
        data["user"] = {
            "id": self.user.id,
            "email": self.user.email,
            "full_name": self.user.full_name or "",
            "is_staff": self.user.is_staff,
            "is_superuser": self.user.is_superuser,
        }
        return data

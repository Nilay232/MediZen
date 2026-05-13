from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.validators import EmailValidator
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone',
                  'date_of_birth', 'weight', 'height', 'blood_group', 'profile_picture',
                  'email_verified')
        read_only_fields = ('email_verified',)

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2', 'first_name', 'last_name',
                  'role', 'phone')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        user.email_verified = False
        user.save()
        # Generate and send OTP
        otp = user.set_otp()
        self.send_otp_email(user.email, otp)
        return user

    def send_otp_email(self, email, otp):
        from django.core.mail import send_mail
        send_mail(
            'Verify your MediZen account',
            f'Your OTP is: {otp}. It will expire in 10 minutes.',
            'noreply@medizen.com',
            [email],
            fail_silently=False,
        )

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")
        if not user.email_verified:
            raise serializers.ValidationError("Email not verified. Please verify OTP.")
        refresh = RefreshToken.for_user(user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        }

class OTPVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)

    def validate(self, data):
        try:
            user = User.objects.get(email=data['email'])
        except User.DoesNotExist:
            raise serializers.ValidationError("User with this email does not exist")
        if not user.is_otp_valid(data['otp']):
            raise serializers.ValidationError("Invalid or expired OTP")
        user.email_verified = True
        user.otp = None
        user.otp_created_at = None
        user.save()
        return user

class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("No user with this email")
        return value

    def save(self):
        email = self.validated_data['email']
        user = User.objects.get(email=email)
        import secrets
        token = secrets.token_urlsafe(32)
        user.reset_password_token = token
        user.reset_token_created_at = timezone.now()
        user.save()
        # Send reset email with link
        from django.core.mail import send_mail
        reset_link = f"https://yourdomain.com/reset-password?token={token}"
        send_mail(
            'Reset your MediZen password',
            f'Click the link to reset your password: {reset_link}',
            'noreply@medizen.com',
            [email],
            fail_silently=False,
        )
        return token

class ResetPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(validators=[validate_password])

    def validate_token(self, value):
        try:
            user = User.objects.get(reset_password_token=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid token")
        if not user.reset_token_created_at or (timezone.now() - user.reset_token_created_at).seconds > 3600:
            raise serializers.ValidationError("Token has expired")
        self.user = user
        return value

    def save(self):
        self.user.set_password(self.validated_data['new_password'])
        self.user.reset_password_token = None
        self.user.reset_token_created_at = None
        self.user.save()
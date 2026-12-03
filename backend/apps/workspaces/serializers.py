from zoneinfo import available_timezones

from rest_framework import serializers

from .models import Invitation, Membership, Role, Workspace

_TZ = available_timezones()
ASSIGNABLE_CHOICES = [(r.value, r.label) for r in Role if r != Role.OWNER]  # roles you can grant (never owner)


class WorkspaceSerializer(serializers.ModelSerializer):
    my_role = serializers.SerializerMethodField()

    class Meta:
        model = Workspace
        fields = ["id", "name", "industry", "country", "timezone", "default_locale", "data_region",
                  "created_at", "my_role"]
        read_only_fields = ["id", "data_region", "created_at"]  # data_region is fixed at creation

    def get_my_role(self, obj) -> str | None:
        return self.context.get("roles", {}).get(obj.pk)

    def validate_name(self, v):
        v = v.strip()
        if len(v) < 2:
            raise serializers.ValidationError("Name must be at least 2 characters.")
        return v

    def validate_country(self, v):
        v = v.strip().upper()
        if len(v) != 2 or not v.isalpha():
            raise serializers.ValidationError("Use a 2-letter country code.")
        return v

    def validate_timezone(self, v):
        if v not in _TZ:
            raise serializers.ValidationError("Unknown time zone.")
        return v


class UserBriefSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField()
    email = serializers.EmailField()


class MemberSerializer(serializers.ModelSerializer):
    user = UserBriefSerializer(read_only=True)

    class Meta:
        model = Membership
        fields = ["id", "role", "created_at", "user"]


class RoleChangeSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=ASSIGNABLE_CHOICES)


class TransferSerializer(serializers.Serializer):
    membership_id = serializers.UUIDField()


class InvitationSerializer(serializers.ModelSerializer):
    status = serializers.SerializerMethodField()

    class Meta:
        model = Invitation
        fields = ["id", "email", "role", "status", "expires_at", "created_at"]  # never the token / its hash

    def get_status(self, obj) -> str:
        if obj.accepted_at:
            return "accepted"
        if obj.revoked_at:
            return "revoked"
        return "pending"


class InvitationCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role = serializers.ChoiceField(choices=ASSIGNABLE_CHOICES)

    def validate_email(self, v):
        return v.strip().lower()


class AcceptInvitationSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=200)


class AcceptedInvitationSerializer(serializers.Serializer):
    workspace_id = serializers.UUIDField()
    role = serializers.CharField()


class AuditEntrySerializer(serializers.Serializer):
    id = serializers.UUIDField()
    action = serializers.CharField()
    actor_email = serializers.CharField()
    target_type = serializers.CharField()
    target_id = serializers.CharField()
    metadata = serializers.DictField()
    created_at = serializers.DateTimeField()


class AuditPageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    results = AuditEntrySerializer(many=True)

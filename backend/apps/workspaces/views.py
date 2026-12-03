from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import exceptions, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from apps.audit.models import AuditLog
from apps.core.serializers import ErrorEnvelopeSerializer
from apps.core.tenancy import TenantAPIView, set_workspace_context

from . import permissions as perms
from . import services
from .models import Invitation, Membership
from .serializers import (
    AcceptedInvitationSerializer,
    AcceptInvitationSerializer,
    AuditEntrySerializer,
    AuditPageSerializer,
    InvitationCreateSerializer,
    InvitationSerializer,
    MemberSerializer,
    RoleChangeSerializer,
    TransferSerializer,
    WorkspaceSerializer,
)

ERR = {400: ErrorEnvelopeSerializer, 401: ErrorEnvelopeSerializer, 403: ErrorEnvelopeSerializer,
       404: ErrorEnvelopeSerializer, 429: ErrorEnvelopeSerializer}


class DomainError(exceptions.APIException):
    """400 business-rule failure that keeps its own stable error code (e.g. `already_member`)."""

    status_code = 400

    def __init__(self, message: str, code: str):
        super().__init__(message, code)


def _api_error(e: services.ServiceError) -> exceptions.APIException:
    if e.status == 403:
        return exceptions.PermissionDenied(e.message, code=e.code)
    if e.status == 404:
        return exceptions.NotFound(e.message, code=e.code)
    return DomainError(e.message, e.code)


def _run(fn, **kwargs):
    try:
        return fn(**kwargs)
    except services.ServiceError as e:
        raise _api_error(e) from e


class WorkspaceView(TenantAPIView):
    """Workspace-scoped endpoint. `roles` maps HTTP method -> allowed roles. Non-members get 404."""

    permission_classes = [IsAuthenticated]
    roles: dict = {}  # method -> set of roles; default: any member

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)  # authentication, IsAuthenticated, throttles
        ws_id = kwargs["workspace_id"]
        member = (Membership.objects.for_workspace(ws_id).filter(user=request.user)
                  .select_related("workspace").first())
        if member is None:
            raise exceptions.NotFound("Not found.")  # same answer for "doesn't exist" and "not yours"
        set_workspace_context(ws_id)
        self.membership, self.ws = member, member.workspace
        allowed = self.roles.get(request.method)
        if allowed is not None and member.role not in allowed:
            raise exceptions.PermissionDenied("You don't have permission to do that.")


# ---------------- workspaces ----------------
class WorkspaceListCreateView(TenantAPIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ws_create"

    def get_throttles(self):
        return super().get_throttles() if self.request.method == "POST" else []

    @extend_schema(responses={200: WorkspaceSerializer(many=True), **ERR})
    def get(self, request):
        members = Membership.objects.for_user(request.user).select_related("workspace").order_by("created_at")
        roles = {m.workspace_id: m.role for m in members}
        data = WorkspaceSerializer([m.workspace for m in members], many=True, context={"roles": roles}).data
        return Response(data)

    @extend_schema(request=WorkspaceSerializer, responses={201: WorkspaceSerializer, **ERR})
    def post(self, request):
        s = WorkspaceSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        ws = _run(services.create_workspace, user=request.user, data=s.validated_data, request=request)
        return Response(WorkspaceSerializer(ws, context={"roles": {ws.pk: "owner"}}).data, status=201)


class WorkspaceDetailView(WorkspaceView):
    roles = {"PATCH": perms.ADMINS}

    @extend_schema(responses={200: WorkspaceSerializer, **ERR})
    def get(self, request, workspace_id):
        return Response(WorkspaceSerializer(self.ws, context={"roles": {self.ws.pk: self.membership.role}}).data)

    @extend_schema(request=WorkspaceSerializer, responses={200: WorkspaceSerializer, **ERR})
    def patch(self, request, workspace_id):
        s = WorkspaceSerializer(self.ws, data=request.data, partial=True)
        s.is_valid(raise_exception=True)
        ws = _run(services.update_workspace, ws=self.ws, actor=request.user, data=s.validated_data, request=request)
        return Response(WorkspaceSerializer(ws, context={"roles": {ws.pk: self.membership.role}}).data)


# ---------------- members ----------------
class MemberListView(WorkspaceView):
    @extend_schema(responses={200: MemberSerializer(many=True), **ERR})
    def get(self, request, workspace_id):
        qs = Membership.objects.for_workspace(self.ws).select_related("user").order_by("created_at")
        return Response(MemberSerializer(qs, many=True).data)


class MemberDetailView(WorkspaceView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ws_write"

    @extend_schema(request=RoleChangeSerializer, responses={200: MemberSerializer, **ERR})
    def patch(self, request, workspace_id, member_id):
        if self.membership.role not in perms.ADMINS:
            raise exceptions.PermissionDenied("You don't have permission to do that.")
        s = RoleChangeSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        m = _run(services.change_role, ws=self.ws, actor=self.membership, member_id=member_id,
                 new_role=s.validated_data["role"], request=request)
        return Response(MemberSerializer(m).data)

    @extend_schema(responses={204: None, **ERR})
    def delete(self, request, workspace_id, member_id):  # removing yourself == leaving
        _run(services.remove_member, ws=self.ws, actor=self.membership, member_id=member_id, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class OwnershipTransferView(WorkspaceView):
    roles = {"POST": {perms.OWNER}}
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ws_write"

    @extend_schema(request=TransferSerializer, responses={204: None, **ERR})
    def post(self, request, workspace_id):
        s = TransferSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        _run(services.transfer_ownership, ws=self.ws, actor=self.membership,
             member_id=s.validated_data["membership_id"], request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ---------------- invitations ----------------
class InvitationListCreateView(WorkspaceView):
    roles = {"GET": perms.ADMINS, "POST": perms.ADMINS}
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ws_invite"

    def get_throttles(self):
        return super().get_throttles() if self.request.method == "POST" else []

    @extend_schema(responses={200: InvitationSerializer(many=True), **ERR})
    def get(self, request, workspace_id):
        qs = Invitation.objects.for_workspace(self.ws).order_by("-created_at")[:200]
        return Response(InvitationSerializer(qs, many=True).data)

    @extend_schema(request=InvitationCreateSerializer, responses={201: InvitationSerializer, **ERR})
    def post(self, request, workspace_id):
        s = InvitationCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        inv = _run(services.create_invitation, ws=self.ws, actor=self.membership, request=request,
                   **s.validated_data)
        return Response(InvitationSerializer(inv).data, status=201)


class InvitationDetailView(WorkspaceView):
    roles = {"DELETE": perms.ADMINS}
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ws_write"

    @extend_schema(responses={204: None, **ERR})
    def delete(self, request, workspace_id, invitation_id):
        _run(services.revoke_invitation, ws=self.ws, actor=self.membership, invitation_id=invitation_id,
             request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class AcceptInvitationView(TenantAPIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ws_invite_accept"

    @extend_schema(request=AcceptInvitationSerializer, responses={200: AcceptedInvitationSerializer, **ERR})
    def post(self, request):
        s = AcceptInvitationSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        member = _run(services.accept_invitation, user=request.user, token=s.validated_data["token"],
                      request=request)
        return Response({"workspace_id": member.workspace_id, "role": member.role})


# ---------------- audit log ----------------
class AuditLogView(WorkspaceView):
    roles = {"GET": perms.ADMINS}

    @extend_schema(
        parameters=[OpenApiParameter("limit", int), OpenApiParameter("offset", int)],
        responses={200: AuditPageSerializer, **ERR},
    )
    def get(self, request, workspace_id):
        def num(name, default, hi):
            try:
                return max(0, min(int(request.query_params.get(name, default)), hi))
            except ValueError:
                raise exceptions.ValidationError({name: ["Must be an integer."]}) from None

        limit, offset = num("limit", 50, 100), num("offset", 0, 10**9)
        qs = AuditLog.objects.for_workspace(self.ws).order_by("-created_at")
        page = list(qs[offset: offset + limit])
        return Response({"count": qs.count(), "results": AuditEntrySerializer(page, many=True).data})

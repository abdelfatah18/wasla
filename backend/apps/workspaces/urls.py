from django.urls import path

from . import views

urlpatterns = [
    path("workspaces/", views.WorkspaceListCreateView.as_view(), name="workspace-list"),
    path("workspaces/<uuid:workspace_id>/", views.WorkspaceDetailView.as_view(), name="workspace-detail"),
    path("workspaces/<uuid:workspace_id>/members/", views.MemberListView.as_view(), name="member-list"),
    path("workspaces/<uuid:workspace_id>/members/<uuid:member_id>/", views.MemberDetailView.as_view(),
         name="member-detail"),
    path("workspaces/<uuid:workspace_id>/ownership/transfer/", views.OwnershipTransferView.as_view(),
         name="ownership-transfer"),
    path("workspaces/<uuid:workspace_id>/invitations/", views.InvitationListCreateView.as_view(),
         name="invitation-list"),
    path("workspaces/<uuid:workspace_id>/invitations/<uuid:invitation_id>/", views.InvitationDetailView.as_view(),
         name="invitation-detail"),
    path("workspaces/<uuid:workspace_id>/audit-log/", views.AuditLogView.as_view(), name="audit-log"),
    path("invitations/accept/", views.AcceptInvitationView.as_view(), name="invitation-accept"),
]

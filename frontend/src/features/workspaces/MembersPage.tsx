import { zodResolver } from "@hookform/resolvers/zod";
import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { useIntl } from "react-intl";
import { useNavigate } from "react-router-dom";
import { z } from "zod";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { Field } from "../../components/ui/Field";
import { SelectField } from "../../components/ui/SelectField";
import { useMe } from "../auth/api";
import { errorMessage } from "../auth/errors";
import { emailRule } from "../auth/forms";
import {
  useChangeRole,
  useInvitations,
  useInvite,
  useMembers,
  useRemoveMember,
  useRevokeInvitation,
  useTransferOwnership,
  type Member,
} from "./api";
import { assignableBy, canManage, isAdmin, type Assignable } from "./roles";
import { useWorkspace } from "./useWorkspace";

export default function MembersPage() {
  const intl = useIntl();
  const ws = useWorkspace();
  const navigate = useNavigate();
  const me = useMe().data;
  const myRole = ws.my_role;
  const members = useMembers(ws.id);
  const changeRole = useChangeRole(ws.id);
  const remove = useRemoveMember(ws.id);
  const [confirming, setConfirming] = useState<string | null>(null);
  const [notice, setNotice] = useState<{ kind: "danger" | "success"; text: string } | null>(null);
  const roleLabel = (r: string) => intl.formatMessage({ id: `role.${r}` as "role.owner" });

  const fail = (e: unknown) => setNotice({ kind: "danger", text: errorMessage(intl, e) });

  const onRole = (m: Member, role: Assignable) =>
    changeRole.mutate({ memberId: m.id, role }, { onSuccess: () => setNotice(null), onError: fail });

  const onRemove = (m: Member, leaving: boolean) =>
    remove.mutate(m.id, {
      onSuccess: () => {
        setConfirming(null);
        setNotice(null);
        if (leaving) navigate("/app", { replace: true });
      },
      onError: (e) => {
        setConfirming(null);
        fail(e);
      },
    });

  return (
    <>
      <h1 className="text-2xl font-semibold text-navy-900">{intl.formatMessage({ id: "members.title" })}</h1>
      {notice && <Alert variant={notice.kind}>{notice.text}</Alert>}
      <Card className="overflow-x-auto p-0">
        <table className="w-full text-start text-sm">
          <thead className="bg-canvas text-muted">
            <tr>
              <th scope="col" className="px-4 py-3 text-start font-medium">{intl.formatMessage({ id: "members.name" })}</th>
              <th scope="col" className="px-4 py-3 text-start font-medium">{intl.formatMessage({ id: "members.role" })}</th>
              <th scope="col" className="px-4 py-3 text-start font-medium">{intl.formatMessage({ id: "members.actions" })}</th>
            </tr>
          </thead>
          <tbody>
            {(members.data ?? []).map((m) => {
              const isMe = m.user.id === me?.id;
              const manageable = canManage(myRole, m.role);
              const leavable = isMe && m.role !== "owner";
              return (
                <tr key={m.id} className="border-t border-line/30">
                  <td className="px-4 py-3">
                    <p className="font-medium text-ink">
                      {m.user.name} {isMe && <span className="text-muted">{intl.formatMessage({ id: "members.you" })}</span>}
                    </p>
                    <p dir="ltr" className="text-start text-muted">{m.user.email}</p>
                  </td>
                  <td className="px-4 py-3">
                    {manageable && !isMe ? (
                      <SelectField
                        hideLabel
                        label={`${intl.formatMessage({ id: "members.role" })}: ${m.user.name}`}
                        value={m.role}
                        onChange={(e) => onRole(m, e.target.value as Assignable)}
                      >
                        {assignableBy(myRole).map((r) => (
                          <option key={r} value={r}>
                            {roleLabel(r)}
                          </option>
                        ))}
                      </SelectField>
                    ) : (
                      <span className="font-medium">{roleLabel(m.role)}</span>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    {(manageable || leavable) &&
                      (confirming === m.id ? (
                        <div className="flex flex-wrap items-center gap-2">
                          <span>
                            {leavable
                              ? intl.formatMessage({ id: "members.leaveConfirm" })
                              : intl.formatMessage({ id: "members.removeConfirm" }, { name: m.user.name })}
                          </span>
                          <Button variant="secondary" loading={remove.isPending} onClick={() => onRemove(m, leavable)}>
                            {intl.formatMessage({ id: "members.confirmYes" })}
                          </Button>
                          <Button variant="ghost" onClick={() => setConfirming(null)}>
                            {intl.formatMessage({ id: "members.cancel" })}
                          </Button>
                        </div>
                      ) : (
                        <Button
                          variant="ghost"
                          aria-label={`${intl.formatMessage({ id: leavable ? "members.leave" : "members.remove" })} ${m.user.name}`}
                          onClick={() => setConfirming(m.id)}
                        >
                          {intl.formatMessage({ id: leavable ? "members.leave" : "members.remove" })}
                        </Button>
                      ))}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </Card>

      {isAdmin(myRole) && <InviteSection wsId={ws.id} myRole={myRole} />}
      {myRole === "owner" && <TransferSection wsId={ws.id} members={members.data ?? []} />}
    </>
  );
}

function InviteSection({ wsId, myRole }: { wsId: string; myRole: string | null }) {
  const intl = useIntl();
  const invitations = useInvitations(wsId, true);
  const invite = useInvite(wsId);
  const revoke = useRevokeInvitation(wsId);
  const [msg, setMsg] = useState<{ kind: "danger" | "success"; text: string } | null>(null);
  const roles = assignableBy(myRole);
  const schema = useMemo(() => z.object({ email: emailRule(intl), role: z.enum(["admin", "agent", "viewer"]) }), [intl]);
  type Values = z.infer<typeof schema>;
  const { register, handleSubmit, reset, formState } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: { email: "", role: roles.includes("agent") ? "agent" : (roles[0] ?? "viewer") },
  });
  const pending = (invitations.data ?? []).filter((i) => i.status === "pending");

  const onSubmit = handleSubmit((values) => {
    setMsg(null);
    invite.mutate(values, {
      onSuccess: () => {
        setMsg({ kind: "success", text: intl.formatMessage({ id: "members.invite.sent" }, { email: values.email }) });
        reset({ email: "", role: values.role });
      },
      onError: (e) => setMsg({ kind: "danger", text: errorMessage(intl, e) }),
    });
  });

  return (
    <Card className="space-y-4">
      <h2 className="text-lg font-semibold text-navy-900">{intl.formatMessage({ id: "members.invite.title" })}</h2>
      {msg && <Alert variant={msg.kind}>{msg.text}</Alert>}
      <form onSubmit={onSubmit} noValidate className="grid gap-3 sm:grid-cols-[1fr_12rem_auto] sm:items-end">
        <Field label={intl.formatMessage({ id: "common.email" })} type="email" dir="ltr" error={formState.errors.email?.message} {...register("email")} />
        <SelectField label={intl.formatMessage({ id: "members.role" })} {...register("role")}>
          {roles.map((r) => (
            <option key={r} value={r}>
              {intl.formatMessage({ id: `role.${r}` as "role.admin" })}
            </option>
          ))}
        </SelectField>
        <Button type="submit" loading={invite.isPending}>
          {intl.formatMessage({ id: "members.invite.submit" })}
        </Button>
      </form>
      <div>
        <h3 className="mb-2 text-sm font-semibold text-ink">{intl.formatMessage({ id: "members.pending" })}</h3>
        {pending.length === 0 ? (
          <p className="text-sm text-muted">{intl.formatMessage({ id: "members.pending.none" })}</p>
        ) : (
          <ul className="divide-y divide-line/30">
            {pending.map((i) => (
              <li key={i.id} className="flex flex-wrap items-center justify-between gap-2 py-2 text-sm">
                <span>
                  <span dir="ltr" className="font-medium">{i.email}</span> · {intl.formatMessage({ id: `role.${i.role}` as "role.admin" })} ·{" "}
                  <span className="text-muted">
                    {intl.formatMessage({ id: "members.expires" }, { date: intl.formatDate(i.expires_at, { dateStyle: "medium" }) })}
                  </span>
                </span>
                <Button
                  variant="ghost"
                  loading={revoke.isPending}
                  aria-label={`${intl.formatMessage({ id: "members.revoke" })} ${i.email}`}
                  onClick={() => revoke.mutate(i.id, { onError: (e) => setMsg({ kind: "danger", text: errorMessage(intl, e) }) })}
                >
                  {intl.formatMessage({ id: "members.revoke" })}
                </Button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </Card>
  );
}

function TransferSection({ wsId, members }: { wsId: string; members: Member[] }) {
  const intl = useIntl();
  const transfer = useTransferOwnership(wsId);
  const admins = members.filter((m) => m.role === "admin");
  const [target, setTarget] = useState("");
  const [confirm, setConfirm] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  return (
    <Card className="space-y-3">
      <h2 className="text-lg font-semibold text-navy-900">{intl.formatMessage({ id: "members.transfer.title" })}</h2>
      <p className="text-sm text-muted">{intl.formatMessage({ id: "members.transfer.body" })}</p>
      {err && <Alert variant="danger">{err}</Alert>}
      {admins.length === 0 ? (
        <p className="text-sm text-muted">{intl.formatMessage({ id: "members.transfer.none" })}</p>
      ) : (
        <div className="flex flex-wrap items-end gap-3">
          <div className="min-w-56">
            <SelectField label={intl.formatMessage({ id: "members.transfer.target" })} value={target} onChange={(e) => { setTarget(e.target.value); setConfirm(false); }}>
              <option value="">—</option>
              {admins.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.user.name}
                </option>
              ))}
            </SelectField>
          </div>
          {!confirm ? (
            <Button variant="secondary" disabled={!target} onClick={() => setConfirm(true)}>
              {intl.formatMessage({ id: "members.transfer.submit" })}
            </Button>
          ) : (
            <>
              <Button loading={transfer.isPending} onClick={() => transfer.mutate(target, { onSuccess: () => { setConfirm(false); setTarget(""); setErr(null); }, onError: (e) => setErr(errorMessage(intl, e)) })}>
                {intl.formatMessage({ id: "members.confirmYes" })}
              </Button>
              <Button variant="ghost" onClick={() => setConfirm(false)}>
                {intl.formatMessage({ id: "members.cancel" })}
              </Button>
            </>
          )}
        </div>
      )}
    </Card>
  );
}

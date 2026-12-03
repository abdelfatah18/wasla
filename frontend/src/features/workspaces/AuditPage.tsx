import { useState } from "react";
import { useIntl } from "react-intl";
import { Navigate } from "react-router-dom";

import { Alert } from "../../components/ui/Alert";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { errorMessage } from "../auth/errors";
import { useAuditLog } from "./api";
import { isAdmin } from "./roles";
import { useWorkspace } from "./useWorkspace";

const PAGE = 50;

export default function AuditPage() {
  const intl = useIntl();
  const ws = useWorkspace();
  const admin = isAdmin(ws.my_role);
  const [offset, setOffset] = useState(0);
  const log = useAuditLog(ws.id, offset, admin);
  if (!admin) return <Navigate to={`/w/${ws.id}`} replace />;
  const data = log.data;
  return (
    <>
      <h1 className="text-2xl font-semibold text-navy-900">{intl.formatMessage({ id: "audit.title" })}</h1>
      {log.isError && <Alert variant="danger">{errorMessage(intl, log.error)}</Alert>}
      <Card className="overflow-x-auto p-0">
        {data && data.results.length === 0 ? (
          <p className="p-4 text-muted">{intl.formatMessage({ id: "audit.empty" })}</p>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-canvas text-muted">
              <tr>
                <th scope="col" className="px-4 py-3 text-start font-medium">{intl.formatMessage({ id: "audit.when" })}</th>
                <th scope="col" className="px-4 py-3 text-start font-medium">{intl.formatMessage({ id: "audit.who" })}</th>
                <th scope="col" className="px-4 py-3 text-start font-medium">{intl.formatMessage({ id: "audit.what" })}</th>
              </tr>
            </thead>
            <tbody>
              {(data?.results ?? []).map((e) => (
                <tr key={e.id} className="border-t border-line/30">
                  <td className="px-4 py-3">{intl.formatDate(e.created_at, { dateStyle: "medium", timeStyle: "short" })}</td>
                  <td dir="ltr" className="px-4 py-3 text-start">{e.actor_email}</td>
                  <td className="px-4 py-3"><code dir="ltr">{e.action}</code></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
      {data && data.count > offset + PAGE && (
        <Button variant="secondary" onClick={() => setOffset(offset + PAGE)}>
          {intl.formatMessage({ id: "audit.more" })}
        </Button>
      )}
    </>
  );
}

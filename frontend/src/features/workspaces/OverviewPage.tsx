import { useIntl } from "react-intl";

import { Card } from "../../components/ui/Card";
import { useWorkspace } from "./useWorkspace";

export default function OverviewPage() {
  const intl = useIntl();
  const ws = useWorkspace();
  return (
    <>
      <h1 className="text-2xl font-semibold text-navy-900">{intl.formatMessage({ id: "app.welcome" }, { name: ws.name })}</h1>
      <Card>
        <p className="text-muted">{intl.formatMessage({ id: "overview.body" })}</p>
      </Card>
    </>
  );
}

import { useOutletContext } from "react-router-dom";

import type { Workspace } from "./api";

export const useWorkspace = () => useOutletContext<{ workspace: Workspace }>().workspace;

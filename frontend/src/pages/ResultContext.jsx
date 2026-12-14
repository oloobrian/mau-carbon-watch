import { createContext, useContext, useState } from "react";

// Shares the latest MonitorResult across Dashboard / Map / Report pages.
const Ctx = createContext(null);
export const useResult = () => useContext(Ctx);

export function ResultProvider({ children }) {
  const [result, setResult] = useState(null);
  return <Ctx.Provider value={{ result, setResult }}>{children}</Ctx.Provider>;
}

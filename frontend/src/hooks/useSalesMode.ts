import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";

export function useSalesMode() {
  const [params, setParams] = useSearchParams();
  const enabled = params.get("demo") === "1" || params.get("sales") === "1";
  const [step, setStep] = useState(Number(params.get("step") || "1"));

  useEffect(() => {
    document.body.classList.toggle("sales-mode", enabled);
    return () => document.body.classList.remove("sales-mode");
  }, [enabled]);

  const setEnabled = (value: boolean) => {
    const next = new URLSearchParams(params);
    if (value) next.set("demo", "1");
    else {
      next.delete("demo");
      next.delete("sales");
      next.delete("step");
    }
    setParams(next, { replace: true });
  };

  const goStep = (n: number) => {
    const next = new URLSearchParams(params);
    next.set("demo", "1");
    next.set("step", String(n));
    setParams(next, { replace: true });
    setStep(n);
  };

  return { enabled, setEnabled, step, goStep };
}

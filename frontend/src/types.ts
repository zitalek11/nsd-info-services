export type ProductId = "cki" | "valuation" | "pif";

export interface Product {
  id: ProductId;
  title: string;
  short: string;
  for_whom: string[];
  tasks: string[];
  examples: string[];
  docs_url: string;
  route: string;
}

export interface ScenarioParamOption {
  value: string;
  label: string;
}

export interface ScenarioParam {
  name: string;
  label: string;
  type: "select" | "text";
  required: boolean;
  options: ScenarioParamOption[];
  help_text?: string | null;
}

export interface ScenarioMeta {
  id: string;
  product: ProductId;
  route: string;
  title: string;
  business_task: string;
  description: string;
  value_what: string;
  value_why: string;
  value_for_systems: string;
  status: "READY" | "NOT_CONFIGURED" | "UNAVAILABLE";
  params: ScenarioParam[];
  api: {
    method: string;
    path: string;
    docs_url: string;
    confirmation_status: string;
    auth: string;
    notes?: string | null;
  };
  visual: string;
  cta_label: string;
}

export interface ScenarioRunResult {
  scenario_id: string;
  status: "READY" | "NOT_CONFIGURED" | "UNAVAILABLE";
  source_mode: "LIVE" | "MOCK" | "NONE";
  fetched_at?: string | null;
  cache_hit: boolean;
  stale: boolean;
  message?: string | null;
  params: Record<string, string>;
  view: any;
  api_view: any;
  is_demo_fixture: boolean;
}

export interface AccessRequestInfo {
  mode: string;
  url?: string | null;
  email?: string | null;
  configured: boolean;
  message: string;
}

export interface ServiceCatalogItem {
  id: string;
  title: string;
  group: string;
  description: string;
  docs_url: string;
  demo_status: "interactive" | "listed" | "external";
  demo_route?: string | null;
  source: string;
  notes?: string | null;
}

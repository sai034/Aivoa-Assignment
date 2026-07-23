export interface ComplaintFields {
  // 1. Origin & customer
  complaint_source: string | null;
  customer_name: string | null;
  // 2. Product & batch
  product_name: string | null;
  product_strength: string | null;
  batch_number: string | null;
  affected_quantity: string | null;
  manufacturing_date: string | null;
  expiry_date: string | null;
  // 3. Facility & material impact
  originating_site_block: string | null;
  impacted_npm: string | null;
  // 4. Defect analysis
  complaint_category: string | null;
  complaint_description: string | null;
  // 5. AI copilot risk assessment
  severity: string | null;
  suggested_next_action: string | null;
  initial_risk_assessment: string | null;
}

export const EMPTY_FIELDS: ComplaintFields = {
  complaint_source: null,
  customer_name: null,
  product_name: null,
  product_strength: null,
  batch_number: null,
  affected_quantity: null,
  manufacturing_date: null,
  expiry_date: null,
  originating_site_block: null,
  impacted_npm: null,
  complaint_category: null,
  complaint_description: null,
  severity: null,
  suggested_next_action: null,
  initial_risk_assessment: null,
};

export interface DuplicateHit {
  id: number;
  complaint_number: string;
  batch_number: string | null;
  product_name: string | null;
  similarity: number;
  reason: string;
}

export interface CopilotResponse {
  reply: string;
  intent: "parse" | "update" | "question";
  fields: ComplaintFields;
  changed_fields: string[];
  status: string;
  duplicates: DuplicateHit[];
  ai_mode: "groq" | "mock";
}

export interface Vocabulary {
  complaint_sources: string[];
  complaint_categories: string[];
  severities: string[];
  statuses: string[];
}

export interface Complaint extends ComplaintFields {
  id: number;
  complaint_number: string;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface AiStatus {
  ai_mode: "groq" | "mock";
  model: string;
  graph_backend: string;
}

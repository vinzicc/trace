export type JobStatus = "queued" | "searching" | "crawling" | "extracting" | "scoring" | "completed" | "failed";

export type NichePack = {
  id: string;
  name: string;
  description: string;
  examples: string[];
  buyer_use_cases?: string[];
  example_queries?: string[];
  templates?: NicheTemplate[];
};

export type NicheTemplate = {
  id: string;
  name: string;
  description: string;
  query: string;
  niche: string;
  city: string;
  country: string;
  max_results: number;
  min_score: number;
};

export type Job = {
  id: string;
  query: string;
  niche_pack: string | null;
  niche: string | null;
  city: string | null;
  country: string | null;
  status: JobStatus;
  total_urls: number;
  processed_urls: number;
  qualified_count: number;
  needs_review_count: number;
  rejected_count: number;
  error_message: string | null;
  max_results: number;
  min_score: number;
  created_at: string;
  updated_at: string;
};

export type Lead = {
  id: string;
  company_name: string | null;
  niche_pack: string | null;
  niche: string | null;
  city: string | null;
  country: string | null;
  website_url: string;
  domain: string;
  core_offering: string | null;
  email: string | null;
  phone: string | null;
  whatsapp: string | null;
  instagram: string | null;
  linkedin: string | null;
  contact_page_url: string | null;
  booking_page_url: string | null;
  platform_signal: string | null;
  chatbot_detected: boolean;
  ai_detected: boolean;
  whatsapp_detected: boolean;
  email_detected: boolean;
  phone_detected: boolean;
  booking_detected: boolean;
  contact_form_detected: boolean;
  manual_workflow_signal: string | null;
  conversion_issue: string | null;
  ai_lead_score: number;
  score_reason: string | null;
  best_pitch_angle: string | null;
  quality_status: "qualified" | "needs_review" | "rejected";
  last_checked_at: string | null;
};

export type DatasetPackage = {
  id: string;
  name: string;
  description: string | null;
  niche_pack: string | null;
  niche: string | null;
  city: string | null;
  country: string | null;
  lead_count: number;
  export_type: string;
  min_score: number;
  subscription_cta_url: string | null;
  custom_request_url: string | null;
  created_at: string;
};

export type JobCreateInput = {
  query: string;
  niche_pack?: string;
  niche?: string;
  city?: string;
  country?: string;
  max_results: number;
  min_score: number;
};

import type { DatasetPackage, Job, JobCreateInput, Lead, NichePack } from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function api<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {})
    },
    ...options
  });
  if (!response.ok) {
    let message = response.statusText;
    try {
      const data = await response.json();
      message = data.detail || message;
    } catch {
      // Response is not JSON.
    }
    throw new Error(message);
  }
  return response.json() as Promise<T>;
}

export const apiClient = {
  async getNichePacks() {
    return api<{ packs: NichePack[] }>("/api/niche-packs");
  },
  async createJob(input: JobCreateInput) {
    return api<{ job_id: string; status: Job["status"] }>("/api/jobs", {
      method: "POST",
      body: JSON.stringify(input)
    });
  },
  async getJob(jobId: string) {
    return api<Job>(`/api/jobs/${jobId}`);
  },
  async getJobLeads(jobId: string, params: Record<string, string | number | boolean | undefined>) {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== "") query.set(key, String(value));
    });
    return api<{ leads: Lead[]; total: number }>(`/api/jobs/${jobId}/leads?${query.toString()}`);
  },
  async createDatasetPackage(payload: {
    name: string;
    description: string;
    job_id: string;
    export_type: string;
    min_score: number;
    lead_limit: number;
    subscription_cta_url?: string;
    custom_request_url?: string;
  }) {
    return api<{ dataset_package_id: string; lead_count: number }>("/api/dataset-packages", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  async listPackages() {
    return api<{ packages: DatasetPackage[] }>("/api/dataset-packages");
  },
  jobExportUrl(jobId: string, format: "csv" | "xlsx", preset: string, minScore: number) {
    const query = new URLSearchParams({ format, export_preset: preset, min_score: String(minScore), quality_status: "qualified" });
    return `${API_BASE_URL}/api/jobs/${jobId}/export?${query.toString()}`;
  },
  packageExportUrl(packageId: string, format: "csv" | "xlsx") {
    return `${API_BASE_URL}/api/dataset-packages/${packageId}/export?format=${format}`;
  }
};

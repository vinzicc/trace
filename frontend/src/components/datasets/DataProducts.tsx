import { Download, PackagePlus, RefreshCw } from "lucide-react";
import type { DatasetPackage, Job } from "../../lib/types";
import { apiClient } from "../../lib/api";
import { formatDate } from "../../lib/utils";
import { Badge } from "../ui/Badge";
import { Button } from "../ui/Button";
import { Input, Select } from "../ui/Field";

export type PackageForm = {
  name: string;
  description: string;
  export_type: string;
  min_score: number;
  lead_limit: number;
  subscription_cta_url: string;
  custom_request_url: string;
};

type Props = {
  job: Job | null;
  form: PackageForm;
  packages: DatasetPackage[];
  loading: boolean;
  onFormChange: (form: PackageForm) => void;
  onCreate: () => void;
  onRefresh: () => void;
};

export function DataProducts({ job, form, packages, loading, onFormChange, onCreate, onRefresh }: Props) {
  function update(patch: Partial<PackageForm>) {
    onFormChange({ ...form, ...patch });
  }

  return (
    <div className="grid min-w-0 gap-5 xl:grid-cols-[380px_minmax(0,1fr)]">
      <div className="rounded-lg border border-white/10 bg-zinc-900 p-4 sm:p-5">
        <div className="mb-4 flex items-start justify-between gap-3">
          <div className="min-w-0">
            <h2 className="text-base font-semibold text-zinc-50">Data product mode</h2>
            <p className="text-sm text-zinc-500">Package qualified leads into sellable datasets.</p>
          </div>
          <PackagePlus className="shrink-0 text-zinc-500" size={20} />
        </div>
        <div className="space-y-3">
          <Input value={form.name} onChange={(event) => update({ name: event.target.value })} placeholder="100 AI-Qualified Aesthetic Clinic Leads" />
          <Input value={form.description} onChange={(event) => update({ description: event.target.value })} placeholder="Dataset description" />
          <Select value={form.export_type} onChange={(event) => update({ export_type: event.target.value })}>
            <option value="free_sample">Free Sample Pack</option>
            <option value="starter_pack">Starter Pack</option>
            <option value="growth_pack">Growth Pack</option>
            <option value="subscription_pack">Subscription Pack</option>
            <option value="custom_pack">Custom Niche Pack</option>
          </Select>
          <div className="grid gap-3 sm:grid-cols-2">
            <Input type="number" min={0} max={100} value={form.min_score} onChange={(event) => update({ min_score: Number(event.target.value) })} />
            <Input type="number" min={1} max={1000} value={form.lead_limit} onChange={(event) => update({ lead_limit: Number(event.target.value) })} />
          </div>
          <Input value={form.subscription_cta_url} onChange={(event) => update({ subscription_cta_url: event.target.value })} placeholder="Subscription CTA URL" />
          <Input value={form.custom_request_url} onChange={(event) => update({ custom_request_url: event.target.value })} placeholder="Custom request URL" />
          <Button className="w-full" variant="primary" disabled={!job || loading || form.name.trim().length < 3} icon={<PackagePlus size={16} />} onClick={onCreate}>
            Create package
          </Button>
        </div>
      </div>
      <div className="min-w-0 overflow-hidden rounded-lg border border-white/10 bg-zinc-900">
        <div className="flex flex-col gap-3 border-b border-white/10 p-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="min-w-0">
            <h2 className="text-base font-semibold text-zinc-50">Dataset packages</h2>
            <p className="text-sm text-zinc-500">{packages.length} packages</p>
          </div>
          <Button className="w-full sm:w-auto" icon={<RefreshCw size={16} />} onClick={onRefresh} disabled={loading}>
            Refresh
          </Button>
        </div>
        <div className="grid gap-3 p-4 lg:grid-cols-2">
          {packages.map((item) => (
            <div key={item.id} className="min-w-0 rounded-lg border border-white/10 bg-zinc-950 p-4">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div className="min-w-0">
                  <h3 className="truncate font-medium text-zinc-100">{item.name}</h3>
                  <p className="mt-1 text-sm text-zinc-500">{item.description || item.niche || "Trace dataset"}</p>
                </div>
                <div className="shrink-0">
                <Badge tone="violet">{item.export_type.replace("_", " ")}</Badge>
                </div>
              </div>
              <div className="mt-4 grid gap-3 text-sm sm:grid-cols-3">
                <Stat label="Leads" value={item.lead_count} />
                <Stat label="Min score" value={item.min_score} />
                <Stat label="Created" value={formatDate(item.created_at)} />
              </div>
              <div className="mt-4 grid gap-2 sm:grid-cols-2">
                <Button className="w-full" icon={<Download size={16} />} onClick={() => (window.location.href = apiClient.packageExportUrl(item.id, "csv"))}>
                  CSV
                </Button>
                <Button className="w-full" icon={<Download size={16} />} onClick={() => (window.location.href = apiClient.packageExportUrl(item.id, "xlsx"))}>
                  XLSX
                </Button>
              </div>
            </div>
          ))}
          {packages.length === 0 ? <div className="col-span-full py-10 text-center text-sm text-zinc-500">No dataset packages yet.</div> : null}
        </div>
      </div>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div>
      <div className="text-xs text-zinc-600">{label}</div>
      <div className="mt-1 truncate text-zinc-300">{value}</div>
    </div>
  );
}

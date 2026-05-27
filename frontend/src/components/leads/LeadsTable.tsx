import { Bot, ExternalLink, Mail, MessageCircle, Phone, RefreshCw, TableProperties } from "lucide-react";
import type { Lead } from "../../lib/types";
import { formatDate } from "../../lib/utils";
import { Badge } from "../ui/Badge";
import { Button } from "../ui/Button";
import { Select } from "../ui/Field";

type Props = {
  leads: Lead[];
  total: number;
  loading: boolean;
  quality: string;
  preset: string;
  onQualityChange: (value: string) => void;
  onPresetChange: (value: string) => void;
  onRefresh: () => void;
  exportUrl?: string;
};

export function LeadsTable({ leads, total, loading, quality, preset, onQualityChange, onPresetChange, onRefresh, exportUrl }: Props) {
  return (
    <div className="min-w-0 overflow-hidden rounded-lg border border-white/10 bg-zinc-900">
      <div className="flex flex-col gap-3 border-b border-white/10 p-4 lg:flex-row lg:items-center lg:justify-between">
        <div className="min-w-0">
          <h2 className="text-base font-semibold text-zinc-50">Lead results</h2>
          <p className="text-sm text-zinc-500">{total} leads found</p>
        </div>
        <div className="grid w-full gap-2 sm:grid-cols-2 lg:w-auto lg:grid-cols-[150px_220px_auto_auto]">
          <Select value={quality} onChange={(event) => onQualityChange(event.target.value)}>
            <option value="">All quality</option>
            <option value="qualified">Qualified</option>
            <option value="needs_review">Needs review</option>
            <option value="rejected">Rejected</option>
          </Select>
          <Select value={preset} onChange={(event) => onPresetChange(event.target.value)}>
            <option value="agency_sales">Agency Sales CSV</option>
            <option value="ai_automation">AI Automation Outreach CSV</option>
            <option value="free_sample">Free Sample CSV</option>
            <option value="starter">Starter CSV</option>
            <option value="subscription">Subscription CSV</option>
          </Select>
          <Button className="w-full" icon={<RefreshCw size={16} />} onClick={onRefresh} disabled={loading}>
            Refresh
          </Button>
          <Button
            className="w-full"
            variant="primary"
            icon={<TableProperties size={16} />}
            disabled={!exportUrl}
            onClick={() => {
              if (exportUrl) window.location.href = exportUrl;
            }}
          >
            Export
          </Button>
        </div>
      </div>
      <div className="table-scrollbar max-w-full overflow-x-auto">
        <table className="w-full min-w-[1120px] border-collapse text-left text-sm">
          <thead className="sticky top-0 z-10 bg-zinc-950 text-xs uppercase text-zinc-500">
            <tr>
              {["Company", "Website", "Niche", "City", "Contact", "WhatsApp", "Platform", "Signals", "AI Score", "Quality", "Best Pitch Angle", "Last Checked"].map((header) => (
                <th key={header} className="border-b border-white/10 px-4 py-3 font-medium">
                  {header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {loading
              ? Array.from({ length: 6 }).map((_, index) => (
                  <tr key={index} className="border-b border-white/5">
                    {Array.from({ length: 12 }).map((__, cell) => (
                      <td key={cell} className="px-4 py-4">
                        <div className="h-4 rounded bg-white/10" />
                      </td>
                    ))}
                  </tr>
                ))
              : leads.map((lead) => <LeadRow key={lead.id} lead={lead} />)}
          </tbody>
        </table>
      </div>
      {!loading && leads.length === 0 ? (
        <div className="flex flex-col items-center justify-center px-6 py-14 text-center">
          <TableProperties className="text-zinc-600" size={28} />
          <p className="mt-3 text-sm font-medium text-zinc-200">No leads match the current filter</p>
          <p className="mt-1 text-sm text-zinc-500">Start a job or loosen the quality filter.</p>
        </div>
      ) : null}
    </div>
  );
}

function LeadRow({ lead }: { lead: Lead }) {
  const tone = lead.quality_status === "qualified" ? "emerald" : lead.quality_status === "rejected" ? "red" : "amber";
  return (
    <tr className="border-b border-white/5 transition hover:bg-white/[0.03]">
      <td className="max-w-[220px] px-4 py-4">
        <div className="truncate font-medium text-zinc-100">{lead.company_name || lead.domain}</div>
        <div className="truncate text-xs text-zinc-500">{lead.core_offering || lead.domain}</div>
      </td>
      <td className="max-w-[190px] px-4 py-4">
        <a href={lead.website_url} target="_blank" rel="noreferrer" className="inline-flex max-w-full items-center gap-1 text-zinc-300 hover:text-violet-300">
          <span className="truncate">{lead.domain}</span>
          <ExternalLink size={13} />
        </a>
      </td>
      <td className="px-4 py-4 text-zinc-300">{lead.niche || "-"}</td>
      <td className="px-4 py-4 text-zinc-300">{lead.city || "-"}</td>
      <td className="px-4 py-4">
        <div className="flex gap-2 text-zinc-400">
          {lead.email ? <Mail size={15} /> : null}
          {lead.phone ? <Phone size={15} /> : null}
          {lead.whatsapp ? <MessageCircle size={15} /> : null}
        </div>
      </td>
      <td className="px-4 py-4 text-zinc-300">{lead.whatsapp ? "Yes" : "No"}</td>
      <td className="px-4 py-4 text-zinc-300">{lead.platform_signal || "-"}</td>
      <td className="px-4 py-4">
        <div className="flex flex-wrap gap-2">
          {lead.chatbot_detected ? <Badge tone="violet">Chat</Badge> : null}
          {lead.booking_detected ? <Badge tone="emerald">Booking</Badge> : null}
          {lead.contact_form_detected ? <Badge tone="zinc">Form</Badge> : null}
          {!lead.chatbot_detected ? <Badge tone="amber">Manual</Badge> : null}
        </div>
      </td>
      <td className="px-4 py-4">
        <Badge tone={lead.ai_lead_score >= 70 ? "emerald" : lead.ai_lead_score >= 50 ? "amber" : "red"}>{lead.ai_lead_score}</Badge>
      </td>
      <td className="px-4 py-4">
        <Badge tone={tone}>{lead.quality_status.replace("_", " ")}</Badge>
      </td>
      <td className="max-w-[280px] px-4 py-4 text-zinc-300">
        <div className="flex items-start gap-2">
          <Bot className="mt-0.5 shrink-0 text-zinc-500" size={15} />
          <span className="line-clamp-2">{lead.best_pitch_angle || lead.conversion_issue || "-"}</span>
        </div>
      </td>
      <td className="px-4 py-4 text-zinc-500">{formatDate(lead.last_checked_at)}</td>
    </tr>
  );
}

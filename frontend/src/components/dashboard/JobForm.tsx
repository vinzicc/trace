import { Play, Search } from "lucide-react";
import type { FormEvent } from "react";
import type { JobCreateInput, NichePack, NicheTemplate } from "../../lib/types";
import { Button } from "../ui/Button";
import { Input, Select } from "../ui/Field";

type Props = {
  packs: NichePack[];
  value: JobCreateInput;
  loading: boolean;
  onChange: (value: JobCreateInput) => void;
  onSubmit: () => void;
};

export function JobForm({ packs, value, loading, onChange, onSubmit }: Props) {
  const selectedPack = packs.find((pack) => pack.id === value.niche_pack);
  const templates = selectedPack?.templates || [];
  const selectedTemplate = templates.find((template) => isCurrentTemplate(template, value));
  function update(patch: Partial<JobCreateInput>) {
    onChange({ ...value, ...patch });
  }
  function applyTemplate(template: NicheTemplate, nichePackId = value.niche_pack) {
    onChange({
      query: template.query,
      niche_pack: nichePackId,
      niche: template.niche,
      city: template.city,
      country: template.country,
      max_results: template.max_results,
      min_score: template.min_score
    });
  }
  function changePack(nichePackId: string) {
    const nextPack = packs.find((pack) => pack.id === nichePackId);
    const firstTemplate = nextPack?.templates?.[0];
    if (firstTemplate) {
      applyTemplate(firstTemplate, nichePackId);
      return;
    }
    update({ niche_pack: nichePackId });
  }
  function submit(event: FormEvent) {
    event.preventDefault();
    onSubmit();
  }

  return (
    <form onSubmit={submit} className="min-w-0 rounded-lg border border-white/10 bg-zinc-900 p-4 sm:p-5">
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="min-w-0">
          <label className="mb-2 block text-xs font-medium uppercase text-zinc-500">Niche pack</label>
          <Select value={value.niche_pack} onChange={(event) => changePack(event.target.value)}>
            {packs.map((pack) => (
              <option key={pack.id} value={pack.id}>
                {pack.name}
              </option>
            ))}
          </Select>
          {selectedPack ? <p className="mt-3 text-sm leading-6 text-zinc-400">{selectedPack.description}</p> : null}
        </div>
        <div className="min-w-0">
          <label className="mb-2 block text-xs font-medium uppercase text-zinc-500">Niche template</label>
          <Select
            value={selectedTemplate?.id || ""}
            onChange={(event) => {
              const template = templates.find((item) => item.id === event.target.value);
              if (template) applyTemplate(template);
            }}
          >
            <option value="">Custom settings</option>
            {templates.map((template) => (
              <option key={template.id} value={template.id}>
                {template.name}
              </option>
            ))}
          </Select>
          {selectedTemplate ? <p className="mt-3 text-sm leading-6 text-zinc-400">{selectedTemplate.description}</p> : null}
        </div>
      </div>
      <div className="mt-4">
        <div className="min-w-0">
          <label className="mb-2 block text-xs font-medium uppercase text-zinc-500">Search query</label>
          <div className="relative">
            <Search className="pointer-events-none absolute left-3 top-3 text-zinc-600" size={16} />
            <input
              value={value.query}
              onChange={(event) => update({ query: event.target.value })}
              placeholder='"klinik kecantikan" "Surabaya" "WhatsApp" "konsultasi" -lowongan'
              className="min-h-12 w-full min-w-0 rounded-md border border-white/10 bg-zinc-950 py-3 pl-10 pr-3 text-sm text-zinc-100 outline-none transition placeholder:text-zinc-600 focus:border-violet-400/60"
            />
          </div>
        </div>
      </div>
      <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        <Input placeholder="Niche" value={value.niche || ""} onChange={(event) => update({ niche: event.target.value })} />
        <Input placeholder="City" value={value.city || ""} onChange={(event) => update({ city: event.target.value })} />
        <Input placeholder="Country" value={value.country || ""} onChange={(event) => update({ country: event.target.value })} />
        <Select value={value.max_results} onChange={(event) => update({ max_results: Number(event.target.value) })}>
          {[25, 50, 100, 300, 500].map((count) => (
            <option key={count} value={count}>
              {count} results
            </option>
          ))}
        </Select>
        <Select value={value.min_score} onChange={(event) => update({ min_score: Number(event.target.value) })}>
          {[50, 60, 70, 80, 90].map((score) => (
            <option key={score} value={score}>
              Min score {score}
            </option>
          ))}
        </Select>
      </div>
      <div className="mt-4 flex justify-stretch sm:justify-end">
        <Button className="w-full sm:w-auto" type="submit" variant="primary" disabled={loading || value.query.trim().length < 3} icon={<Play size={16} />}>
          Start job
        </Button>
      </div>
    </form>
  );
}

function isCurrentTemplate(template: NicheTemplate, value: JobCreateInput) {
  return (
    template.query === value.query &&
    template.niche === (value.niche || "") &&
    template.city === (value.city || "") &&
    template.country === (value.country || "") &&
    template.max_results === value.max_results &&
    template.min_score === value.min_score
  );
}

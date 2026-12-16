// Copie para src/services/api.ts no seu projeto React + Vite. Nenhum componente visual.
export type Area = 'tech' | 'marketing' | 'design';
export type Modality = 'remote' | 'hybrid' | 'onsite' | 'unknown';
export type Job = {
  id: string; source: string; source_key: string; company: string; title: string;
  description: string; location: string; regions: string[]; areas: Area[]; skills: string[];
  modality: Modality; remote_scope: 'worldwide' | 'brazil_possible' | 'other_region' | 'unknown' | 'not_applicable';
  url: string; published_at: string | null; updated_at: string | null;
  last_seen: string | null; salary: string | null; demo: boolean;
};
export type Filters = {q?: string; area?: Area; region?: string; modality?: Modality; brazil_remote?: boolean; limit?: number; offset?: number};
export type Page<T> = {total: number; items: T[]};
export type Match = {job: Job; score: number | null; matched_skills: string[]; skills_not_found: string[]};
export type MatchPage = Page<Match> & {cv_skills: string[]; method: string};
const base = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '');
function query(filters: Filters) {
  const p = new URLSearchParams();
  for (const [key, val] of Object.entries(filters)) if (val !== undefined && val !== '') p.set(key, String(val));
  return p.toString();
}
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(base + path, init);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(typeof body.detail === 'string' ? body.detail : `Erro HTTP ${response.status}`);
  }
  return response.json() as Promise<T>;
}
export function getJobs(filters: Filters = {}, signal?: AbortSignal) {
  return request<Page<Job>>('/jobs?' + query(filters), {signal});
}
export function getJob(id: string, signal?: AbortSignal) {
  return request<Job>('/jobs/' + encodeURIComponent(id), {signal});
}
export function matchCV(file: File, filters: Filters = {}, signal?: AbortSignal) {
  const form = new FormData(); form.append('file', file);
  return request<MatchPage>('/match?' + query(filters), {method: 'POST', body: form, signal});
}

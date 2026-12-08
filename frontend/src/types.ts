export type Item = {
  id: string;
  name: string;
  category: string;
  description: string;
  verification: string;
  updated_at: string;
  source_key: string;
  structured: {
    stats: Record<string, unknown>;
    attacks: Record<string, unknown>[];
    artwork: { url?: string; credit: string };
    mod?: {
      max_rank: number;
      base_drain: number;
      polarity: string;
      rarity: string;
      ranks: { stats: string[] }[];
      compatibility: { equipment_types: string[]; resolved: boolean };
    };
    extras: Record<string, unknown>;
    patch_history: unknown[];
  };
  sources?: {
    source: string;
    url: string;
    revision: string;
    retrieved_at: string;
    license: string;
  }[];
};
export type Status = {
  counts: Record<string, number>;
  sources: {
    id: string;
    status: string;
    message: string;
    last_success: string | null;
    details: Record<string, unknown>;
  }[];
  run: null | {
    status: string;
    progress: number;
    changed: number;
    failed: number;
    conflicts: number;
    finished_at: string;
  };
  total_sources: number;
  database_bytes: number;
  cached_images: number;
  interval_hours: number;
  auto_sync: boolean;
  admin_token_required: boolean;
  last_success: string | null;
  game_version: { name: string; date: string; url: string } | null;
};
export async function api<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch("/api" + url, options);
  if (!response.ok) {
    let detail = "The request could not be completed.";
    try {
      detail = (await response.json()).detail || detail;
    } catch {
      /* Keep safe fallback */
    }
    throw new Error(
      typeof detail === "string" ? detail : "Please check the supplied values.",
    );
  }
  return response.json();
}
export const date = (value: string | null | undefined) =>
  value ? new Date(value).toLocaleString() : "Not yet synchronized";

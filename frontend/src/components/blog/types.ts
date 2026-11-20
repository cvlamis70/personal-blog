/** A post as exposed by the templates' data attributes. */
export interface PostSummary {
  id: string;
  title: string;
  creator: string;
  /** ISO 8601, from `{{ post.created_at|date:'c' }}`. */
  createdAt: string;
  excerpt: string;
  url: string;
  editUrl?: string;
  deleteUrl?: string;
}

export function toPostSummary(data: DOMStringMap): PostSummary {
  return {
    id: data.id ?? "",
    title: data.title ?? "",
    creator: data.creator ?? "",
    createdAt: data.createdAt ?? "",
    excerpt: data.excerpt ?? "",
    url: data.url ?? "#",
    editUrl: data.editUrl,
    deleteUrl: data.deleteUrl,
  };
}

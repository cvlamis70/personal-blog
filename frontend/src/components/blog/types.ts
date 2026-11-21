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
  likeCount: number;
  commentCount: number;
  /** Whether the logged-in user liked this post. */
  liked: boolean;
}

/** A comment as exposed by `<li data-comment>` in blog/post.html. */
export interface PostComment {
  id: string;
  author: string;
  /** ISO 8601. */
  createdAt: string;
  content: string;
  canDelete: boolean;
  deleteUrl: string;
  /** Only the author can edit (the post owner can only delete). */
  canEdit: boolean;
  editUrl: string;
  edited: boolean;
  /** ISO 8601, the last edit. */
  updatedAt: string;
}

const count = (value: string | undefined) => Math.max(0, Number.parseInt(value ?? "", 10) || 0);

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
    likeCount: count(data.likeCount),
    commentCount: count(data.commentCount),
    liked: data.liked === "1",
  };
}

/** Read every comment, taking the text from the element so line breaks survive. */
export function readComments(el: HTMLElement): PostComment[] {
  return Array.from(el.querySelectorAll<HTMLElement>("[data-comment]")).map((node) => ({
    id: node.dataset.id ?? "",
    author: node.dataset.author ?? "",
    createdAt: node.dataset.createdAt ?? "",
    content: node.querySelector("[data-comment-content]")?.textContent ?? "",
    canDelete: node.dataset.canDelete === "1",
    deleteUrl: node.dataset.deleteUrl ?? "",
    canEdit: node.dataset.canEdit === "1",
    editUrl: node.dataset.editUrl ?? "",
    edited: node.dataset.edited === "1",
    updatedAt: node.dataset.updatedAt ?? "",
  }));
}

export { count as parseCount };

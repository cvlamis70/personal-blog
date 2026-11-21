import { useDeferredValue, useMemo, useState } from "react";
import { NotebookPen, PenLine, Search, SearchX } from "lucide-react";
import { PostCard } from "../components/blog/PostCard";
import { PostTabs } from "../components/blog/PostTabs";
import type { PostSummary } from "../components/blog/types";
import { Button } from "../components/ui/Button";
import { EmptyState } from "../components/ui/EmptyState";
import { PageHeader } from "../components/ui/PageHeader";
import { plural, timestamp } from "../lib/format";
import styles from "./PostList.module.css";

export interface PostListProps {
  posts: PostSummary[];
  currentUser: string;
  urls: { all: string; mine: string; create: string };
}

type Sort = "newest" | "oldest" | "title" | "liked";

export function sortPosts(posts: PostSummary[], sort: Sort): PostSummary[] {
  const sorted = [...posts];
  if (sort === "title") sorted.sort((a, b) => a.title.localeCompare(b.title));
  // most liked first; ties go to the newer post
  else if (sort === "liked")
    sorted.sort((a, b) => b.likeCount - a.likeCount || timestamp(b.createdAt) - timestamp(a.createdAt));
  else sorted.sort((a, b) => (timestamp(b.createdAt) - timestamp(a.createdAt)) * (sort === "newest" ? 1 : -1));
  return sorted;
}

export function PostList({ posts, currentUser, urls }: PostListProps) {
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState<Sort>("newest");
  const deferredQuery = useDeferredValue(query);

  const visible = useMemo(() => {
    const needle = deferredQuery.trim().toLowerCase();
    const filtered = needle
      ? posts.filter((post) => `${post.title} ${post.creator} ${post.excerpt}`.toLowerCase().includes(needle))
      : posts;
    return sortPosts(filtered, sort);
  }, [posts, deferredQuery, sort]);

  return (
    <div className="page">
      <PageHeader
        eyebrow="Community"
        title="Posts"
        description={`${plural(posts.length, "post")} from everyone on the blog.`}
        actions={
          <Button href={urls.create} icon={<PenLine aria-hidden="true" />}>
            Write a post
          </Button>
        }
      />

      <div className={styles.toolbar}>
        <PostTabs current="all" allUrl={urls.all} mineUrl={urls.mine} />
        {posts.length > 0 && (
          <div className={styles.filters}>
            <label className={styles.search}>
              <Search aria-hidden="true" />
              <span className="visually-hidden">Search posts</span>
              <input
                type="search"
                placeholder="Search by title, author or text"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
              />
            </label>
            <label className={styles.sort}>
              <span className="visually-hidden">Sort posts</span>
              <select value={sort} onChange={(event) => setSort(event.target.value as Sort)}>
                <option value="newest">Newest first</option>
                <option value="oldest">Oldest first</option>
                <option value="liked">Most liked</option>
                <option value="title">Title A–Z</option>
              </select>
            </label>
          </div>
        )}
      </div>

      {posts.length === 0 ? (
        <EmptyState
          icon={<NotebookPen />}
          title="No posts yet"
          action={
            <Button href={urls.create} icon={<PenLine aria-hidden="true" />}>
              Write the first post
            </Button>
          }
        >
          Nobody has written anything yet. Be the first.
        </EmptyState>
      ) : visible.length === 0 ? (
        <EmptyState
          icon={<SearchX />}
          title="No matching posts"
          action={
            <Button variant="secondary" onClick={() => setQuery("")}>
              Clear search
            </Button>
          }
        >
          Nothing matches “{deferredQuery}”. Try a different word.
        </EmptyState>
      ) : (
        <>
          {deferredQuery && (
            <p className={styles.count} aria-live="polite">
              {plural(visible.length, "result")}
            </p>
          )}
          <div className={styles.grid}>
            {visible.map((post) => (
              <PostCard key={post.id} post={post} badge={post.creator === currentUser ? "Yours" : undefined} />
            ))}
          </div>
        </>
      )}
    </div>
  );
}

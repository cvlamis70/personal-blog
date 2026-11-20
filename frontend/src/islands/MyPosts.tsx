import { useMemo } from "react";
import { Eye, NotebookPen, Pencil, PenLine } from "lucide-react";
import { DeletePostButton } from "../components/blog/DeletePostButton";
import { PostCard } from "../components/blog/PostCard";
import { PostTabs } from "../components/blog/PostTabs";
import type { PostSummary } from "../components/blog/types";
import { Button } from "../components/ui/Button";
import { EmptyState } from "../components/ui/EmptyState";
import { PageHeader } from "../components/ui/PageHeader";
import { plural } from "../lib/format";
import { sortPosts } from "./PostList";
import styles from "./PostList.module.css";

export interface MyPostsProps {
  posts: PostSummary[];
  urls: { all: string; mine: string; create: string };
}

export function MyPosts({ posts, urls }: MyPostsProps) {
  const sorted = useMemo(() => sortPosts(posts, "newest"), [posts]);

  return (
    <div className="page">
      <PageHeader
        eyebrow="Your writing"
        title="My posts"
        description={posts.length ? `You've written ${plural(posts.length, "post")}.` : undefined}
        actions={
          <Button href={urls.create} icon={<PenLine aria-hidden="true" />}>
            Write a post
          </Button>
        }
      />

      <div className={styles.toolbar}>
        <PostTabs current="mine" allUrl={urls.all} mineUrl={urls.mine} />
      </div>

      {sorted.length === 0 ? (
        <EmptyState
          icon={<NotebookPen />}
          title="You haven't written anything yet"
          action={
            <Button href={urls.create} icon={<PenLine aria-hidden="true" />}>
              Write your first post
            </Button>
          }
        >
          Your posts will show up here, ready to edit or delete.
        </EmptyState>
      ) : (
        <div className={styles.grid}>
          {sorted.map((post) => (
            <PostCard
              key={post.id}
              post={post}
              actions={
                <>
                  <Button href={post.url} variant="ghost" size="sm" icon={<Eye aria-hidden="true" />}>
                    View
                  </Button>
                  {post.editUrl && (
                    <Button href={post.editUrl} variant="ghost" size="sm" icon={<Pencil aria-hidden="true" />}>
                      Edit
                    </Button>
                  )}
                  {post.deleteUrl && <DeletePostButton title={post.title} deleteUrl={post.deleteUrl} />}
                </>
              }
            />
          ))}
        </div>
      )}
    </div>
  );
}

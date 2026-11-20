import type { ReactNode } from "react";
import { PostMeta } from "./PostMeta";
import type { PostSummary } from "./types";
import styles from "./PostCard.module.css";

interface PostCardProps {
  post: PostSummary;
  badge?: string;
  /** Actions shown in the card footer (edit/delete). */
  actions?: ReactNode;
}

/** The whole card is clickable through the title link's stretched hit area. */
export function PostCard({ post, badge, actions }: PostCardProps) {
  return (
    <article className={styles.card}>
      <div className={styles.top}>
        <PostMeta creator={post.creator} createdAt={post.createdAt} />
        {badge && <span className={styles.badge}>{badge}</span>}
      </div>
      <h2 className={styles.title}>
        <a href={post.url} className={styles.link}>
          {post.title}
        </a>
      </h2>
      {post.excerpt && <p className={styles.excerpt}>{post.excerpt}</p>}
      {actions && <div className={styles.actions}>{actions}</div>}
    </article>
  );
}

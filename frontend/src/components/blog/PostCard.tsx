import type { ReactNode } from "react";
import { Heart, MessageCircle } from "lucide-react";
import { cx } from "../../lib/cx";
import { plural } from "../../lib/format";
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
      <p
        className={styles.stats}
        aria-label={`${plural(post.likeCount, "like")}${post.liked ? " (including yours)" : ""}, ${plural(post.commentCount, "comment")}`}
      >
        <span className={cx(styles.stat, post.liked && styles.liked)} title={post.liked ? "You liked this" : undefined}>
          <Heart aria-hidden="true" />
          {post.likeCount}
        </span>
        <span className={styles.stat}>
          <MessageCircle aria-hidden="true" />
          {post.commentCount}
        </span>
      </p>
      {actions && <div className={styles.actions}>{actions}</div>}
    </article>
  );
}

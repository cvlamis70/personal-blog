import { ArrowLeft, Pencil } from "lucide-react";
import { DeletePostButton } from "../components/blog/DeletePostButton";
import { PostMeta } from "../components/blog/PostMeta";
import { Button } from "../components/ui/Button";
import { readingMinutes } from "../lib/format";
import styles from "./PostDetail.module.css";

export interface PostDetailProps {
  title: string;
  content: string;
  creator: string;
  createdAt: string;
  isOwner: boolean;
  urls: { back: string; edit: string; delete: string };
}

export function PostDetail({ title, content, creator, createdAt, isOwner, urls }: PostDetailProps) {
  return (
    <article className={`page ${styles.article}`}>
      <a href={urls.back} className={styles.back}>
        <ArrowLeft aria-hidden="true" />
        All posts
      </a>

      <header className={styles.header}>
        <h1 className={styles.title}>{title}</h1>
        <div className={styles.metaRow}>
          <PostMeta creator={creator} createdAt={createdAt} extra={`${readingMinutes(content)} min read`} size="md" />
          {isOwner && (
            <div className={styles.ownerActions}>
              <Button href={urls.edit} variant="secondary" size="sm" icon={<Pencil aria-hidden="true" />}>
                Edit
              </Button>
              <DeletePostButton title={title} deleteUrl={urls.delete} />
            </div>
          )}
        </div>
      </header>

      <div className={styles.content}>{content}</div>
    </article>
  );
}

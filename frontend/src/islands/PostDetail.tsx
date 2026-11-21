import { ArrowLeft, MessageCircle, Pencil } from "lucide-react";
import { CommentSection } from "../components/blog/CommentSection";
import { DeletePostButton } from "../components/blog/DeletePostButton";
import { LikeButton } from "../components/blog/LikeButton";
import { PostMeta } from "../components/blog/PostMeta";
import type { PostComment } from "../components/blog/types";
import { Button } from "../components/ui/Button";
import { plural, readingMinutes } from "../lib/format";
import styles from "./PostDetail.module.css";

export interface PostDetailProps {
  title: string;
  content: string;
  creator: string;
  currentUser: string;
  createdAt: string;
  isOwner: boolean;
  csrf: string;
  liked: boolean;
  likeCount: number;
  comments: PostComment[];
  commentMaxLength: number;
  commentErrors: string[];
  editCommentErrors: string[];
  urls: { back: string; edit: string; delete: string; like: string; comment: string };
}

export function PostDetail({
  title,
  content,
  creator,
  currentUser,
  createdAt,
  isOwner,
  csrf,
  liked,
  likeCount,
  comments,
  commentMaxLength,
  commentErrors,
  editCommentErrors,
  urls,
}: PostDetailProps) {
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

      <div className={styles.engagement}>
        <LikeButton action={urls.like} csrf={csrf} initialLiked={liked} initialCount={likeCount} />
        <a href="#comments" className={styles.commentsLink}>
          <MessageCircle aria-hidden="true" />
          {plural(comments.length, "comment")}
        </a>
      </div>

      <CommentSection
        comments={comments}
        currentUser={currentUser}
        postCreator={creator}
        action={urls.comment}
        csrf={csrf}
        maxLength={commentMaxLength}
        errors={commentErrors}
        editErrors={editCommentErrors}
      />
    </article>
  );
}

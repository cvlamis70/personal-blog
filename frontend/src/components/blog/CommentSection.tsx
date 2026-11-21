import { useEffect, useRef, useState } from "react";
import { MessageCircle, Send, Trash2 } from "lucide-react";
import { formatDate, formatDateTime } from "../../lib/format";
import { Avatar } from "../ui/Avatar";
import { Button } from "../ui/Button";
import { ConfirmDialog } from "../ui/ConfirmDialog";
import { CsrfInput } from "../ui/CsrfInput";
import { TextAreaField } from "../ui/Field";
import type { PostComment } from "./types";
import styles from "./CommentSection.module.css";

interface CommentSectionProps {
  comments: PostComment[];
  currentUser: string;
  postCreator: string;
  /** POST target: blog.views.add_comment. */
  action: string;
  csrf: string;
  maxLength: number;
  /** "Your comment must be between …" from the view, after a rejected comment. */
  errors: string[];
}

// The view redirects after a rejected comment, so the text would be lost; keep
// a copy while it's being sent and restore it if the server says no.
const draftKey = (action: string) => `comment-draft:${action}`;

function loadDraft(action: string): string {
  try {
    return sessionStorage.getItem(draftKey(action)) ?? "";
  } catch {
    return "";
  }
}

function saveDraft(action: string, value: string | null) {
  try {
    if (value === null) sessionStorage.removeItem(draftKey(action));
    else sessionStorage.setItem(draftKey(action), value);
  } catch {
    // storage blocked (private mode): nothing to restore, which is fine
  }
}

function DeleteCommentButton({ comment, csrf }: { comment: PostComment; csrf: string }) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const formRef = useRef<HTMLFormElement>(null);

  return (
    <form ref={formRef} method="POST" action={comment.deleteUrl}>
      <CsrfInput token={csrf} />
      <Button
        variant="ghost"
        size="sm"
        icon={<Trash2 aria-hidden="true" />}
        aria-label={`Delete comment by ${comment.author}`}
        onClick={() => setOpen(true)}
      >
        Delete
      </Button>
      <ConfirmDialog
        open={open}
        title="Delete this comment?"
        confirmLabel="Delete comment"
        busy={busy}
        onCancel={() => setOpen(false)}
        onConfirm={() => {
          setBusy(true);
          formRef.current?.submit();
        }}
      >
        The comment by <strong>{comment.author}</strong> will be permanently removed.
      </ConfirmDialog>
    </form>
  );
}

export function CommentSection({ comments, currentUser, postCreator, action, csrf, maxLength, errors }: CommentSectionProps) {
  const [content, setContent] = useState(() => (errors.length ? loadDraft(action) : ""));
  const [submitting, setSubmitting] = useState(false);
  const sectionRef = useRef<HTMLElement>(null);
  const formRef = useRef<HTMLFormElement>(null);
  const empty = content.trim().length === 0;

  useEffect(() => {
    // the comment went through (or there was nothing to restore): forget the draft
    if (!errors.length) saveDraft(action, null);
    // The views redirect to "#comments". The browser tried to scroll there before
    // React rendered this section, so scroll again now that it exists.
    if (window.location.hash === "#comments") sectionRef.current?.scrollIntoView();
  }, [action, errors.length]);

  return (
    <section id="comments" ref={sectionRef} className={styles.section} aria-labelledby="comments-title">
      <h2 id="comments-title" className={styles.title}>
        Comments <span className={styles.total}>{comments.length}</span>
      </h2>

      {comments.length === 0 ? (
        <p className={styles.empty}>
          <MessageCircle aria-hidden="true" />
          No comments yet. Be the first to respond.
        </p>
      ) : (
        <ol className={styles.list}>
          {comments.map((comment) => (
            <li key={comment.id} className={styles.comment}>
              <Avatar name={comment.author} size="sm" />
              <div className={styles.body}>
                <div className={styles.meta}>
                  <span className={styles.author}>{comment.author}</span>
                  {comment.author === postCreator && <span className={styles.badge}>Author</span>}
                  {comment.author === currentUser && comment.author !== postCreator && (
                    <span className={styles.badge}>You</span>
                  )}
                  <span aria-hidden="true">·</span>
                  <time dateTime={comment.createdAt} title={formatDateTime(comment.createdAt)}>
                    {formatDate(comment.createdAt)}
                  </time>
                  {comment.canDelete && (
                    <div className={styles.actions}>
                      <DeleteCommentButton comment={comment} csrf={csrf} />
                    </div>
                  )}
                </div>
                <p className={styles.content}>{comment.content}</p>
              </div>
            </li>
          ))}
        </ol>
      )}

      <form
        ref={formRef}
        method="POST"
        action={action}
        className={styles.form}
        onSubmit={(event) => {
          if (empty) {
            event.preventDefault();
            return;
          }
          saveDraft(action, content);
          setSubmitting(true);
        }}
        onKeyDown={(event) => {
          if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
            event.preventDefault();
            formRef.current?.requestSubmit();
          }
        }}
      >
        <CsrfInput token={csrf} />
        <TextAreaField
          label="Add a comment"
          name="content"
          required
          rows={3}
          maxLength={maxLength}
          placeholder="Write a comment…"
          value={content}
          onChange={(event) => setContent(event.target.value)}
          errors={errors}
          aside={
            <span className={content.length > maxLength - 50 ? styles.limit : undefined}>
              {content.length}/{maxLength}
            </span>
          }
        />
        <div className={styles.formActions}>
          <span className={styles.shortcut}>
            <kbd>Ctrl</kbd> + <kbd>Enter</kbd> to post
          </span>
          <Button type="submit" disabled={empty || submitting} icon={<Send aria-hidden="true" />}>
            {submitting ? "Posting…" : "Post comment"}
          </Button>
        </div>
      </form>
    </section>
  );
}

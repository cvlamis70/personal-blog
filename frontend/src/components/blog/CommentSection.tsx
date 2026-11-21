import { useEffect, useLayoutEffect, useRef, useState, type KeyboardEvent } from "react";
import { MessageCircle, Pencil, Save, Send, Trash2 } from "lucide-react";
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
  /** "Your comment must be between …" from add_comment, after a rejected comment. */
  errors: string[];
  /** "Your edited comment must be between …" from edit_comment, after a rejected edit. */
  editErrors: string[];
}

/*
 * The views redirect after a rejected comment or edit, so the text would be
 * lost. While a form is being sent we keep a copy in sessionStorage and put it
 * back if the server says no.
 */
function load(key: string): string | null {
  try {
    return sessionStorage.getItem(key);
  } catch {
    return null;
  }
}

function save(key: string, value: string | null) {
  try {
    if (value === null) sessionStorage.removeItem(key);
    else sessionStorage.setItem(key, value);
  } catch {
    // storage blocked (private mode): nothing to restore, which is fine
  }
}

const newDraftKey = (action: string) => `comment-draft:${action}`;
const editDraftKey = (action: string) => `comment-edit-draft:${action}`;

interface EditDraft {
  id: string;
  content: string;
}

function loadEditDraft(action: string): EditDraft | null {
  try {
    const draft = JSON.parse(load(editDraftKey(action)) ?? "null") as EditDraft | null;
    return draft && typeof draft.id === "string" && typeof draft.content === "string" ? draft : null;
  } catch {
    return null;
  }
}

/** Ctrl/Cmd + Enter submits the form the textarea is in. */
function submitOnCtrlEnter(event: KeyboardEvent<HTMLFormElement>) {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    event.preventDefault();
    event.currentTarget.requestSubmit();
  }
}

function CharacterCount({ length, max }: { length: number; max: number }) {
  return (
    <span className={length > max - 50 ? styles.limit : undefined}>
      {length}/{max}
    </span>
  );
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

interface EditCommentFormProps {
  comment: PostComment;
  csrf: string;
  maxLength: number;
  initialContent: string;
  errors: string[];
  /** Called just before the form is sent, with the text being sent. */
  onSubmit: (content: string) => void;
  onCancel: () => void;
}

/** A real POST form to blog.views.edit_comment, which redirects back to #comments. */
function EditCommentForm({ comment, csrf, maxLength, initialContent, errors, onSubmit, onCancel }: EditCommentFormProps) {
  const [content, setContent] = useState(initialContent);
  const [submitting, setSubmitting] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const empty = content.trim().length === 0;
  const unchanged = content.trim() === comment.content.trim();

  // focus the box with the cursor at the end, ready to type
  useLayoutEffect(() => {
    const textarea = textareaRef.current;
    if (!textarea) return;
    textarea.focus();
    textarea.setSelectionRange(textarea.value.length, textarea.value.length);
  }, []);

  return (
    <form
      method="POST"
      action={comment.editUrl}
      className={styles.editForm}
      onSubmit={(event) => {
        if (empty || unchanged) {
          event.preventDefault();
          return;
        }
        onSubmit(content);
        setSubmitting(true);
      }}
      onKeyDown={(event) => {
        if (event.key === "Escape" && !submitting) {
          event.preventDefault();
          onCancel();
          return;
        }
        submitOnCtrlEnter(event);
      }}
    >
      <CsrfInput token={csrf} />
      <TextAreaField
        ref={textareaRef}
        label="Edit your comment"
        name="content"
        required
        rows={3}
        maxLength={maxLength}
        value={content}
        onChange={(event) => setContent(event.target.value)}
        errors={errors}
        aside={<CharacterCount length={content.length} max={maxLength} />}
      />
      <div className={styles.formActions}>
        <span className={styles.shortcut}>
          <kbd>Esc</kbd> to cancel
        </span>
        <Button variant="ghost" size="sm" onClick={onCancel} disabled={submitting}>
          Cancel
        </Button>
        <Button type="submit" size="sm" disabled={empty || unchanged || submitting} icon={<Save aria-hidden="true" />}>
          {submitting ? "Saving…" : "Save"}
        </Button>
      </div>
    </form>
  );
}

interface CommentItemProps {
  comment: PostComment;
  currentUser: string;
  postCreator: string;
  csrf: string;
  maxLength: number;
  editing: boolean;
  /** Text to start the editor with (a restored draft), else the comment itself. */
  editDraft: string | null;
  editErrors: string[];
  onEdit: () => void;
  onCancelEdit: () => void;
  onSubmitEdit: (content: string) => void;
}

function CommentItem({
  comment,
  currentUser,
  postCreator,
  csrf,
  maxLength,
  editing,
  editDraft,
  editErrors,
  onEdit,
  onCancelEdit,
  onSubmitEdit,
}: CommentItemProps) {
  const editButtonRef = useRef<HTMLButtonElement>(null);
  const wasEditing = useRef(editing);

  // after Cancel / Esc, give focus back to the Edit button instead of losing it
  useEffect(() => {
    if (wasEditing.current && !editing) editButtonRef.current?.focus();
    wasEditing.current = editing;
  }, [editing]);

  return (
    <li className={styles.comment}>
      <Avatar name={comment.author} size="sm" />
      <div className={styles.body}>
        <div className={styles.meta}>
          <span className={styles.author}>{comment.author}</span>
          {comment.author === postCreator && <span className={styles.badge}>Author</span>}
          {comment.author === currentUser && comment.author !== postCreator && <span className={styles.badge}>You</span>}
          <span aria-hidden="true">·</span>
          <time dateTime={comment.createdAt} title={formatDateTime(comment.createdAt)}>
            {formatDate(comment.createdAt)}
          </time>
          {comment.edited && (
            <span className={styles.edited} title={`Edited ${formatDateTime(comment.updatedAt)}`}>
              (edited)
            </span>
          )}
          {!editing && (comment.canEdit || comment.canDelete) && (
            <div className={styles.actions}>
              {comment.canEdit && (
                <Button
                  ref={editButtonRef}
                  variant="ghost"
                  size="sm"
                  icon={<Pencil aria-hidden="true" />}
                  aria-label="Edit your comment"
                  onClick={onEdit}
                >
                  Edit
                </Button>
              )}
              {comment.canDelete && <DeleteCommentButton comment={comment} csrf={csrf} />}
            </div>
          )}
        </div>
        {editing ? (
          <EditCommentForm
            comment={comment}
            csrf={csrf}
            maxLength={maxLength}
            initialContent={editDraft ?? comment.content}
            errors={editErrors}
            onSubmit={onSubmitEdit}
            onCancel={onCancelEdit}
          />
        ) : (
          <p className={styles.content}>{comment.content}</p>
        )}
      </div>
    </li>
  );
}

export function CommentSection({
  comments,
  currentUser,
  postCreator,
  action,
  csrf,
  maxLength,
  errors,
  editErrors,
}: CommentSectionProps) {
  const [content, setContent] = useState(() => (errors.length ? (load(newDraftKey(action)) ?? "") : ""));
  const [submitting, setSubmitting] = useState(false);
  // a rejected edit reopens the editor on that comment with what was typed
  const [restored] = useState(() => (editErrors.length ? loadEditDraft(action) : null));
  const [editingId, setEditingId] = useState<string | null>(() =>
    restored && comments.some((comment) => comment.id === restored.id) ? restored.id : null,
  );
  const sectionRef = useRef<HTMLElement>(null);
  const empty = content.trim().length === 0;

  useEffect(() => {
    // the comment or edit went through (or there was nothing to restore): forget the drafts
    if (!errors.length) save(newDraftKey(action), null);
    if (!editErrors.length) save(editDraftKey(action), null);
    // The views redirect to "#comments". The browser tried to scroll there before
    // React rendered this section, so scroll again now that it exists.
    if (window.location.hash === "#comments") sectionRef.current?.scrollIntoView();
  }, [action, errors.length, editErrors.length]);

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
          {comments.map((comment) => {
            const isRestored = restored?.id === comment.id;
            return (
              <CommentItem
                key={comment.id}
                comment={comment}
                currentUser={currentUser}
                postCreator={postCreator}
                csrf={csrf}
                maxLength={maxLength}
                editing={editingId === comment.id}
                editDraft={isRestored ? restored.content : null}
                editErrors={isRestored ? editErrors : []}
                onEdit={() => setEditingId(comment.id)}
                onCancelEdit={() => setEditingId(null)}
                onSubmitEdit={(text) => save(editDraftKey(action), JSON.stringify({ id: comment.id, content: text }))}
              />
            );
          })}
        </ol>
      )}

      <form
        method="POST"
        action={action}
        className={styles.form}
        onSubmit={(event) => {
          if (empty) {
            event.preventDefault();
            return;
          }
          save(newDraftKey(action), content);
          setSubmitting(true);
        }}
        onKeyDown={submitOnCtrlEnter}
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
          aside={<CharacterCount length={content.length} max={maxLength} />}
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

import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Save, Send } from "lucide-react";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { CsrfInput } from "../components/ui/CsrfInput";
import { TextAreaField, TextField } from "../components/ui/Field";
import { PageHeader } from "../components/ui/PageHeader";
import { plural, readingMinutes, wordCount } from "../lib/format";
import form from "../components/ui/Form.module.css";
import styles from "./PostForm.module.css";

export interface PostFormProps {
  mode: "create" | "edit";
  action: string;
  csrf: string;
  initialTitle: string;
  initialContent: string;
  cancelUrl: string;
}

/** Post.title is CharField(max_length=100). */
const TITLE_MAX = 100;

export function PostForm({ mode, action, csrf, initialTitle, initialContent, cancelUrl }: PostFormProps) {
  const [title, setTitle] = useState(initialTitle);
  const [content, setContent] = useState(initialContent);
  const [submitting, setSubmitting] = useState(false);
  const formRef = useRef<HTMLFormElement>(null);
  const contentRef = useRef<HTMLTextAreaElement>(null);
  const dirty = title !== initialTitle || content !== initialContent;

  // Warn before leaving with unsaved changes.
  useEffect(() => {
    if (!dirty || submitting) return;
    const onBeforeUnload = (event: BeforeUnloadEvent) => event.preventDefault();
    window.addEventListener("beforeunload", onBeforeUnload);
    return () => window.removeEventListener("beforeunload", onBeforeUnload);
  }, [dirty, submitting]);

  // Grow the textarea with its content.
  useLayoutEffect(() => {
    const textarea = contentRef.current;
    if (!textarea) return;
    textarea.style.height = "auto";
    textarea.style.height = `${Math.max(textarea.scrollHeight + 2, 256)}px`;
  }, [content]);

  const words = wordCount(content);
  const editing = mode === "edit";

  return (
    <div className={`page ${styles.page}`}>
      <PageHeader
        eyebrow={editing ? "Editing" : "New post"}
        title={editing ? "Edit post" : "Write a post"}
        description={editing ? "Update your post and save the changes." : "Give it a clear title, then say what's on your mind."}
      />
      <Card padding="lg">
        <form
          ref={formRef}
          method="POST"
          action={action}
          className={form.form}
          onSubmit={() => setSubmitting(true)}
          onKeyDown={(event) => {
            if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
              event.preventDefault();
              formRef.current?.requestSubmit();
            }
          }}
        >
          <CsrfInput token={csrf} />
          <TextField
            label="Title"
            name="title"
            required
            maxLength={TITLE_MAX}
            autoFocus={!editing}
            placeholder="A title that sums it up"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            aside={
              <span className={title.length > TITLE_MAX - 10 ? styles.limit : undefined}>
                {title.length}/{TITLE_MAX}
              </span>
            }
          />
          <TextAreaField
            ref={contentRef}
            label="Content"
            name="content"
            required
            placeholder="Start writing…"
            value={content}
            onChange={(event) => setContent(event.target.value)}
            aside={words > 0 ? `${plural(words, "word")} · ${readingMinutes(content)} min read` : undefined}
          />
          <div className={`${form.actions} ${styles.actions}`}>
            <span className={styles.shortcut}>
              <kbd>Ctrl</kbd> + <kbd>Enter</kbd> to {editing ? "save" : "publish"}
            </span>
            <Button href={cancelUrl} variant="ghost">
              Cancel
            </Button>
            <Button
              type="submit"
              disabled={submitting || (editing && !dirty)}
              icon={editing ? <Save aria-hidden="true" /> : <Send aria-hidden="true" />}
            >
              {submitting ? (editing ? "Saving…" : "Publishing…") : editing ? "Save changes" : "Publish"}
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
}

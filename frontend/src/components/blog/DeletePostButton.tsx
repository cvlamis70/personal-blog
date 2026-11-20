import { useState } from "react";
import { Trash2 } from "lucide-react";
import { Button } from "../ui/Button";
import { ConfirmDialog } from "../ui/ConfirmDialog";

interface DeletePostButtonProps {
  title: string;
  deleteUrl: string;
  size?: "sm" | "md";
}

/**
 * Deleting is a GET to the existing `delete-post` view, so after confirming we
 * just navigate there; Django deletes, redirects and shows its message.
 */
export function DeletePostButton({ title, deleteUrl, size = "sm" }: DeletePostButtonProps) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);

  return (
    <>
      <Button variant="ghost" size={size} icon={<Trash2 aria-hidden="true" />} onClick={() => setOpen(true)}>
        Delete
      </Button>
      <ConfirmDialog
        open={open}
        title="Delete this post?"
        confirmLabel="Delete post"
        busy={busy}
        onCancel={() => setOpen(false)}
        onConfirm={() => {
          setBusy(true);
          window.location.assign(deleteUrl);
        }}
      >
        <strong>“{title}”</strong> will be permanently removed. This can’t be undone.
      </ConfirmDialog>
    </>
  );
}

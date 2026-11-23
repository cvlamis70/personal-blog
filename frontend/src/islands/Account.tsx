import { BadgeCheck, ChevronRight, KeyRound, LogOut, MailWarning, NotebookPen, PenLine, Shield, Trash2 } from "lucide-react";
import { useRef, useState, type ReactNode } from "react";
import { Avatar } from "../components/ui/Avatar";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { ConfirmDialog } from "../components/ui/ConfirmDialog";
import { CsrfInput } from "../components/ui/CsrfInput";
import { GoogleLogo } from "../components/ui/GoogleButton";
import styles from "./Account.module.css";

export interface AccountProps {
  username: string;
  email: string;
  regularUser: boolean;
  superuser: boolean;
  /** False for accounts created with "Continue with Google" (no password set). */
  hasPassword: boolean;
  emailVerified: boolean;
  googleConnected: boolean;
  csrf: string;
  urls: {
    changePassword: string;
    myPosts: string;
    createPost: string;
    logout: string;
    admin: string;
    verifyEmail: string;
    /** POST target: users.views.delete_account (regular users only). */
    deleteAccount: string;
    /** Set when Google sign-in is configured and not yet connected. */
    googleConnect: string | null;
  };
}

function ActionRow({ href, icon, label, description }: { href: string; icon: ReactNode; label: string; description: string }) {
  return (
    <a href={href} className={styles.row}>
      <span className={styles.rowIcon} aria-hidden="true">
        {icon}
      </span>
      <span className={styles.rowText}>
        <span className={styles.rowLabel}>{label}</span>
        <span className={styles.rowDescription}>{description}</span>
      </span>
      <ChevronRight className={styles.chevron} aria-hidden="true" />
    </a>
  );
}

/** A row whose action is a POST (needs the CSRF token), styled like ActionRow. */
function PostRow({ action, csrf, icon, label, description }: { action: string; csrf: string; icon: ReactNode; label: string; description: string }) {
  return (
    <form method="POST" action={action}>
      <CsrfInput token={csrf} />
      <button type="submit" className={styles.row}>
        <span className={styles.rowIcon} aria-hidden="true">
          {icon}
        </span>
        <span className={styles.rowText}>
          <span className={styles.rowLabel}>{label}</span>
          <span className={styles.rowDescription}>{description}</span>
        </span>
        <ChevronRight className={styles.chevron} aria-hidden="true" />
      </button>
    </form>
  );
}

/** "Delete account" row: asks first, then POSTs to users.views.delete_account. */
function DeleteAccountRow({ action, csrf, username }: { action: string; csrf: string; username: string }) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const formRef = useRef<HTMLFormElement>(null);

  return (
    <form ref={formRef} method="POST" action={action}>
      <CsrfInput token={csrf} />
      <button type="button" className={`${styles.row} ${styles.dangerRow}`} onClick={() => setOpen(true)}>
        <span className={styles.rowIcon} aria-hidden="true">
          <Trash2 />
        </span>
        <span className={styles.rowText}>
          <span className={styles.rowLabel}>Delete account</span>
          <span className={styles.rowDescription}>Permanently remove your account and everything you've posted</span>
        </span>
        <ChevronRight className={styles.chevron} aria-hidden="true" />
      </button>
      <ConfirmDialog
        open={open}
        title="Delete your account?"
        confirmLabel="Delete my account"
        busy={busy}
        onCancel={() => setOpen(false)}
        onConfirm={() => {
          setBusy(true);
          formRef.current?.submit();
        }}
      >
        The account <strong>{username}</strong>, all of its posts, and its comments and likes will be permanently
        deleted. This can't be undone.
      </ConfirmDialog>
    </form>
  );
}

export function Account({
  username,
  email,
  regularUser,
  superuser,
  hasPassword,
  emailVerified,
  googleConnected,
  csrf,
  urls,
}: AccountProps) {
  return (
    <div className={`page ${styles.page}`}>
      <Card padding="lg" className={styles.profile}>
        <Avatar name={username} size="lg" />
        <div className={styles.identity}>
          <p className={styles.eyebrow}>Your account</p>
          <h1 className={styles.name}>Welcome, {username}</h1>
        </div>
        <dl className={styles.details}>
          <div>
            <dt>Username</dt>
            <dd>{username}</dd>
          </div>
          <div>
            <dt>Email</dt>
            <dd className={styles.emailValue}>
              {email || "Not set"}
              {/* admins are created from the terminal and don't confirm their email */}
              {email &&
                regularUser &&
                (emailVerified ? (
                  <span className={styles.verified}>
                    <BadgeCheck aria-hidden="true" /> Confirmed
                  </span>
                ) : (
                  <span className={styles.unverified}>
                    <MailWarning aria-hidden="true" /> Not confirmed
                  </span>
                ))}
            </dd>
          </div>
          {googleConnected && (
            <div>
              <dt>Sign-in</dt>
              <dd className={styles.signIn}>
                <GoogleLogo className={styles.signInLogo} /> {hasPassword ? "Password or Google" : "Google account"}
              </dd>
            </div>
          )}
        </dl>
        {regularUser && email && !emailVerified && (
          <form method="POST" action={urls.verifyEmail} className={styles.confirmNotice}>
            <CsrfInput token={csrf} />
            <p>
              <strong>Confirm your email address.</strong> We'll send a link to {email}; opening it proves this address is
              yours.
            </p>
            <Button type="submit" size="sm" icon={<MailWarning />}>
              Send confirmation link
            </Button>
          </form>
        )}
      </Card>

      <Card padding="md" className={styles.actions} aria-label="Account actions">
        {regularUser && (
          <>
            <ActionRow href={urls.myPosts} icon={<NotebookPen />} label="My posts" description="Edit or delete what you've written" />
            <ActionRow href={urls.createPost} icon={<PenLine />} label="Write a post" description="Share something new" />
          </>
        )}
        {regularUser && urls.googleConnect && !googleConnected && (
          <PostRow
            action={urls.googleConnect}
            csrf={csrf}
            icon={<GoogleLogo />}
            label="Connect Google account"
            description="Also sign in with Google, keeping your password"
          />
        )}
        {superuser && <ActionRow href={urls.admin} icon={<Shield />} label="Admin" description="Manage users and posts" />}
        {hasPassword && (
          <ActionRow href={urls.changePassword} icon={<KeyRound />} label="Change password" description="Update your login password" />
        )}
        <ActionRow href={urls.logout} icon={<LogOut />} label="Log out" description="End your session on this device" />
      </Card>

      {/* admins get a 403 from delete_account, so they don't see it */}
      {regularUser && urls.deleteAccount && (
        <Card padding="md" className={styles.actions} aria-label="Delete account">
          <DeleteAccountRow action={urls.deleteAccount} csrf={csrf} username={username} />
        </Card>
      )}
    </div>
  );
}

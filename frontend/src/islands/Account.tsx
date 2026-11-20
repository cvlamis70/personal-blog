import { BadgeCheck, ChevronRight, KeyRound, LogOut, MailWarning, NotebookPen, PenLine, Shield } from "lucide-react";
import type { ReactNode } from "react";
import { Avatar } from "../components/ui/Avatar";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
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
    </div>
  );
}

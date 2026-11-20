import { useEffect, useState, type ReactNode } from "react";
import { LogOut, Menu, NotebookPen, PenLine, Shield, X } from "lucide-react";
import { cx } from "../../lib/cx";
import { Avatar } from "../ui/Avatar";
import { BlogletMark } from "../ui/BlogletMark";
import { Button } from "../ui/Button";
import { ThemeToggle } from "./ThemeToggle";
import styles from "./Navbar.module.css";

export interface NavUrls {
  home: string;
  login: string;
  register: string;
  posts: string;
  createPost: string;
  account: string;
  logout: string;
  admin: string;
}

export interface NavbarProps {
  authenticated: boolean;
  superuser: boolean;
  staff: boolean;
  username: string;
  path: string;
  urls: NavUrls;
}

interface NavLink {
  href: string;
  label: string;
  icon: ReactNode;
  /** Path prefixes that count as "this section". */
  match: string[];
}

function isActive(path: string, link: NavLink): boolean {
  return link.match.some((prefix) => path === prefix || path.startsWith(`${prefix}/`));
}

export function Navbar({ authenticated, superuser, staff, username, path, urls }: NavbarProps) {
  const [open, setOpen] = useState(false);
  // Same rules as the original template: blog pages are for regular users only.
  const regularUser = authenticated && !superuser && !staff;

  const links: NavLink[] = regularUser
    ? [
        { href: urls.posts, label: "Posts", icon: <NotebookPen aria-hidden="true" />, match: [urls.posts, "/post", "/my-posts"] },
        { href: urls.createPost, label: "Write", icon: <PenLine aria-hidden="true" />, match: [urls.createPost, "/edit-post"] },
      ]
    : [];
  if (authenticated && superuser) {
    links.push({ href: urls.admin, label: "Admin", icon: <Shield aria-hidden="true" />, match: [urls.admin] });
  }

  useEffect(() => {
    if (!open) return;
    const onKey = (event: KeyboardEvent) => event.key === "Escape" && setOpen(false);
    const onResize = () => window.innerWidth >= 768 && setOpen(false);
    window.addEventListener("keydown", onKey);
    window.addEventListener("resize", onResize);
    return () => {
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("resize", onResize);
    };
  }, [open]);

  const accountActive = path === urls.account || path.startsWith("/change-password");

  return (
    <div className={styles.bar}>
      <div className={styles.inner}>
        <a href={urls.home} className={styles.brand}>
          <BlogletMark className={styles.logo} />
          <span>
            Blog<span className={styles.brandAccent}>let</span>
          </span>
        </a>

        <nav aria-label="Main" className={styles.primary}>
          {links.map((link) => (
            <a
              key={link.href}
              href={link.href}
              className={cx(styles.link, isActive(path, link) && styles.active)}
              aria-current={isActive(path, link) ? "page" : undefined}
            >
              {link.icon}
              {link.label}
            </a>
          ))}
        </nav>

        <div className={styles.end}>
          <ThemeToggle />
          {authenticated ? (
            <>
              <a
                href={urls.account}
                className={cx(styles.account, accountActive && styles.active)}
                aria-current={accountActive ? "page" : undefined}
              >
                <Avatar name={username} size="sm" />
                <span className={styles.username}>{username}</span>
              </a>
              <Button href={urls.logout} variant="ghost" size="sm" icon={<LogOut aria-hidden="true" />} className={styles.desktopOnly}>
                Log out
              </Button>
            </>
          ) : (
            <div className={styles.desktopOnly}>
              <Button href={urls.login} variant="ghost" size="sm">
                Log in
              </Button>
              <Button href={urls.register} size="sm">
                Register
              </Button>
            </div>
          )}
          <button
            type="button"
            className={styles.menuButton}
            aria-expanded={open}
            aria-controls="mobile-menu"
            aria-label={open ? "Close menu" : "Open menu"}
            onClick={() => setOpen((v) => !v)}
          >
            {open ? <X aria-hidden="true" /> : <Menu aria-hidden="true" />}
          </button>
        </div>
      </div>

      {open && (
        <nav id="mobile-menu" aria-label="Main" className={styles.mobileMenu}>
          {links.map((link) => (
            <a
              key={link.href}
              href={link.href}
              className={cx(styles.mobileLink, isActive(path, link) && styles.active)}
              aria-current={isActive(path, link) ? "page" : undefined}
            >
              {link.icon}
              {link.label}
            </a>
          ))}
          {authenticated ? (
            <a href={urls.logout} className={styles.mobileLink}>
              <LogOut aria-hidden="true" />
              Log out
            </a>
          ) : (
            <div className={styles.mobileAuth}>
              <Button href={urls.login} variant="secondary" block>
                Log in
              </Button>
              <Button href={urls.register} block>
                Register
              </Button>
            </div>
          )}
        </nav>
      )}
    </div>
  );
}

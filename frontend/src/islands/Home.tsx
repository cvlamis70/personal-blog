import { ArrowRight, BookOpen, NotebookPen, PenLine } from "lucide-react";
import { BlogletMark } from "../components/ui/BlogletMark";
import { Button } from "../components/ui/Button";
import styles from "./Home.module.css";

export interface HomeProps {
  authenticated: boolean;
  regularUser: boolean;
  username: string;
  urls: {
    posts: string;
    createPost: string;
    register: string;
    login: string;
    account: string;
    admin: string;
  };
}

export function Home({ authenticated, regularUser, username, urls }: HomeProps) {
  const features = [
    { icon: <PenLine />, title: "Write", body: "Publish your thoughts in a clean, distraction-free editor." },
    { icon: <BookOpen />, title: "Read", body: "Browse every post from the community, newest first." },
    { icon: <NotebookPen />, title: "Manage", body: "Edit or delete your own posts at any time from My posts." },
  ];

  return (
    <div className="page">
      <section className={styles.hero}>
        <div className={styles.copy}>
          <p className={styles.eyebrow}>{authenticated ? `Hello, ${username}` : "A personal blog"}</p>
          <h1 className={styles.title}>Welcome to the blog</h1>
          <p className={styles.lead}>
            A small place to share your ideas and read what others are writing.
          </p>
          <div className={styles.ctas}>
            {!authenticated && (
              <>
                <Button href={urls.register} size="lg" icon={<ArrowRight aria-hidden="true" />}>
                  Get started
                </Button>
                <Button href={urls.login} size="lg" variant="secondary">
                  Log in
                </Button>
              </>
            )}
            {regularUser && (
              <>
                <Button href={urls.posts} size="lg" icon={<BookOpen aria-hidden="true" />}>
                  Browse posts
                </Button>
                <Button href={urls.createPost} size="lg" variant="secondary" icon={<PenLine aria-hidden="true" />}>
                  Write a post
                </Button>
              </>
            )}
            {authenticated && !regularUser && (
              <>
                <Button href={urls.admin} size="lg">
                  Open admin
                </Button>
                <Button href={urls.account} size="lg" variant="secondary">
                  Your account
                </Button>
              </>
            )}
          </div>
        </div>
        <div className={styles.art}>
          <BlogletMark className={styles.mark} size={160} />
          <p className={styles.wordmark}>
            Blog<span>let</span>
          </p>
        </div>
      </section>

      <section className={styles.features} aria-label="What you can do">
        {features.map((feature) => (
          <div key={feature.title} className={styles.feature}>
            <span className={styles.featureIcon} aria-hidden="true">
              {feature.icon}
            </span>
            <h2 className={styles.featureTitle}>{feature.title}</h2>
            <p className={styles.featureBody}>{feature.body}</p>
          </div>
        ))}
      </section>
    </div>
  );
}

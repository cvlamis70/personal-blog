import { Component, StrictMode, Suspense, type ComponentType, type ErrorInfo, type ReactNode } from "react";
import { createRoot } from "react-dom/client";

export interface Island {
  mount(el: HTMLElement): void;
}

/**
 * Restores the server-rendered fallback markup if a component crashes, so a
 * front-end bug never leaves a blank page. The markup is the HTML Django
 * already rendered (and escaped) for this element.
 */
class FallbackBoundary extends Component<{ html: string; children: ReactNode }, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("Component crashed, showing server-rendered fallback.", error, info.componentStack);
  }

  render() {
    if (this.state.failed) return <div dangerouslySetInnerHTML={{ __html: this.props.html }} />;
    return this.props.children;
  }
}

/**
 * Pair a component with a function that reads its props from the mount
 * element's server-rendered markup.
 */
export function island<P extends object>(View: ComponentType<P>, read: (el: HTMLElement) => P): Island {
  return {
    mount(el) {
      const props = read(el);
      const fallbackHtml = el.innerHTML;
      el.replaceChildren();
      el.dataset.mounted = "true";
      createRoot(el).render(
        <StrictMode>
          <FallbackBoundary html={fallbackHtml}>
            <Suspense fallback={null}>
              <View {...props} />
            </Suspense>
          </FallbackBoundary>
        </StrictMode>,
      );
    },
  };
}

"use client";

import { useEffect, useRef } from "react";

const SELECTOR = "[data-scroll-reveal]";
const ANIMATION_ID = "home-scroll-reveal";

/** One-shot, native-scroll entrances. Unenhanced content is never hidden. */
export function useHomeScrollReveals({
  paused,
  reduced,
}: {
  paused: boolean;
  reduced: boolean;
}) {
  const root = useRef<HTMLDivElement>(null);
  const seen = useRef(new WeakSet<HTMLElement>());

  useEffect(() => {
    const container = root.current;
    if (!container) return;
    const targets = Array.from(
      container.querySelectorAll<HTMLElement>(SELECTOR),
    );
    const visible = (node: HTMLElement) => {
      const box = node.getBoundingClientRect();
      return (
        box.width > 0 &&
        box.height > 0 &&
        box.bottom > 0 &&
        box.top < innerHeight &&
        box.right > 0 &&
        box.left < innerWidth
      );
    };

    if (paused || reduced) {
      container.dataset.scrollReveals = reduced ? "reduced" : "paused";
      for (const node of targets) {
        node.dataset.revealState = "static";
        if (visible(node)) seen.current.add(node);
      }
      return;
    }
    if (
      !("IntersectionObserver" in window) ||
      typeof Element.prototype.animate !== "function"
    ) {
      container.dataset.scrollReveals = "unsupported";
      targets.forEach((node) => {
        node.dataset.revealState = "static";
      });
      return;
    }

    container.dataset.scrollReveals = "active";
    const animations = new Map<HTMLElement, Animation>();
    const individualTranslate =
      typeof CSS !== "undefined" && CSS.supports("translate", "1px 0");
    const finish = (node: HTMLElement) => {
      seen.current.add(node);
      node.dataset.revealState = "revealed";
      const animation = animations.get(node);
      if (animation) {
        animation.onfinish = null;
        animation.cancel();
        animations.delete(node);
      }
      observer.unobserve(node);
    };
    const finishAll = () => {
      for (const node of animations.keys()) finish(node);
    };
    const enter = (node: HTMLElement) => {
      observer.unobserve(node);
      seen.current.add(node);
      // Keyboard navigation and background tabs should reveal content immediately.
      if (document.hidden || node.contains(document.activeElement)) {
        finish(node);
        return;
      }
      const compact = matchMedia("(max-width: 700px)").matches;
      const box = node.getBoundingClientRect();
      const travel = compact ? 22 : 48;
      // Keep every horizontal entrance inside the viewport, including 320px phones.
      const left = Math.min(travel, Math.max(0, box.left - 8));
      const right = Math.min(travel, Math.max(0, innerWidth - box.right - 8));
      const vertical = compact ? 20 : 28;
      const offsets: Record<string, [number, number]> = {
        left: [-left, 0],
        right: [right, 0],
        up: [0, vertical],
        down: [0, -vertical],
      };
      const [x, y] = offsets[node.dataset.scrollReveal || "up"] || offsets.up;
      const delay = Math.max(
        0,
        Math.min(180, Number(node.dataset.revealDelay) || 0),
      );
      const baseTransform = getComputedStyle(node).transform;
      const frames: Keyframe[] = individualTranslate
        ? [
            { opacity: 0, translate: `${x}px ${y}px` },
            { opacity: 1, translate: "0px 0px" },
          ]
        : [
            {
              opacity: 0,
              transform: `translate3d(${x}px,${y}px,0) ${baseTransform === "none" ? "" : baseTransform}`,
            },
            { opacity: 1, transform: baseTransform },
          ];
      try {
        const animation = node.animate(frames, {
          duration: compact ? 740 : 880,
          delay,
          easing: "cubic-bezier(.22,1,.36,1)",
          fill: "backwards",
          iterations: 1,
        });
        animation.id = ANIMATION_ID;
        animations.set(node, animation);
        node.dataset.revealState = "running";
        node.dataset.revealCount = String(
          Number(node.dataset.revealCount || 0) + 1,
        );
        animation.onfinish = () => finish(node);
      } catch {
        // Unsupported animation implementations must fail open, not hide content.
        finish(node);
      }
    };
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          const node = entry.target as HTMLElement;
          if (
            !seen.current.has(node) &&
            entry.isIntersecting &&
            entry.intersectionRatio > 0
          )
            enter(node);
        }
      },
      // Start just before the viewport edge, so visible text never flashes
      // fully on screen and then disappears to begin its entrance.
      { threshold: 0.01, rootMargin: "0px 0px 24px 0px" },
    );

    for (const node of targets) {
      const box = node.getBoundingClientRect();
      // Hydration, deep links and resuming motion must not replay content
      // already in view (or passed while motion was switched off).
      if (seen.current.has(node) || (box.height > 0 && box.top < innerHeight)) {
        seen.current.add(node);
        node.dataset.revealState = "revealed";
      } else {
        node.dataset.revealState = "waiting";
        observer.observe(node);
      }
    }
    const revealInteraction = (event: Event) => {
      if (!(event.target instanceof Node)) return;
      for (const node of targets) {
        if (node.contains(event.target)) finish(node);
      }
    };
    const revealAnchor = () => {
      if (!location.hash) return;
      try {
        const anchor = document.getElementById(
          decodeURIComponent(location.hash.slice(1)),
        );
        if (!anchor) return;
        for (const node of targets) {
          if (visible(node) && (anchor.contains(node) || node.contains(anchor)))
            finish(node);
        }
      } catch {
        // An invalid URL fragment must not interrupt the page.
      }
    };
    const visibility = () => {
      if (document.hidden) finishAll();
    };
    revealAnchor();
    container.addEventListener("focusin", revealInteraction);
    container.addEventListener("pointerdown", revealInteraction, true);
    window.addEventListener("resize", finishAll, { passive: true });
    window.addEventListener("hashchange", revealAnchor);
    document.addEventListener("visibilitychange", visibility);
    return () => {
      observer.disconnect();
      finishAll();
      container.removeEventListener("focusin", revealInteraction);
      container.removeEventListener("pointerdown", revealInteraction, true);
      window.removeEventListener("resize", finishAll);
      window.removeEventListener("hashchange", revealAnchor);
      document.removeEventListener("visibilitychange", visibility);
    };
  }, [paused, reduced]);

  return root;
}

import { useRef, useEffect } from "react";
import { PostCard } from "./PostCard";
import { PostCreationForm } from "./PostCreationForm";
import type { SocialPost, SocialUser } from "../../types/social";

export interface SocialFeedProps {
  posts: SocialPost[];
  currentUser: SocialUser;
  onNewPost: (content: string) => void;
  onLike: (postId: string) => void;
  onComment: (postId: string, content: string) => void;
  onShare: (postId: string) => void;
  onLoadMore?: () => void;
  hasMore?: boolean;
  isLoadingMore?: boolean;
  className?: string;
}

/**
 * Infinite scroll placeholder - intersection observer target
 * When this element becomes visible, onLoadMore is triggered
 */
const InfiniteScrollPlaceholder = ({
  onLoadMore,
  hasMore = true,
  isLoadingMore = false,
}: {
  onLoadMore?: () => void;
  hasMore?: boolean;
  isLoadingMore?: boolean;
}) => {
  const sentinelRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!onLoadMore || !hasMore || isLoadingMore) return;

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0]?.isIntersecting) {
          onLoadMore();
        }
      },
      { rootMargin: "200px", threshold: 0 }
    );

    const el = sentinelRef.current;
    if (el) observer.observe(el);
    return () => observer.disconnect();
  }, [onLoadMore, hasMore, isLoadingMore]);

  if (!hasMore) {
    return (
      <div className="py-12 text-center">
        <p className="text-sm text-gray-500 dark:text-gray-400">
          You've reached the end of the feed
        </p>
      </div>
    );
  }

  return (
    <div
      ref={sentinelRef}
      className="flex flex-col items-center justify-center py-12"
      data-infinite-scroll-sentinel
    >
      {isLoadingMore ? (
        <div className="flex items-center gap-2 text-gray-500 dark:text-gray-400">
          <svg
            className="w-5 h-5 animate-spin"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
          </svg>
          <span className="text-sm">Loading more...</span>
        </div>
      ) : (
        <p className="text-sm text-gray-500 dark:text-gray-400">
          Scroll for more
        </p>
      )}
    </div>
  );
};

export const SocialFeed = ({
  posts,
  currentUser,
  onNewPost,
  onLike,
  onComment,
  onShare,
  onLoadMore,
  hasMore = true,
  isLoadingMore = false,
  className = "",
}: SocialFeedProps) => {
  return (
    <div className={`space-y-6 max-w-2xl mx-auto ${className}`}>
      <PostCreationForm
        currentUser={currentUser}
        onSubmit={onNewPost}
        className="mb-6"
      />

      <div className="space-y-6">
        {posts.map((post) => (
          <PostCard
            key={post.id}
            post={post}
            onLike={onLike}
            onComment={onComment}
            onShare={onShare}
          />
        ))}
      </div>

      <InfiniteScrollPlaceholder
        onLoadMore={onLoadMore}
        hasMore={hasMore}
        isLoadingMore={isLoadingMore}
      />
    </div>
  );
};

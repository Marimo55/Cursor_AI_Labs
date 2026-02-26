import { useState, useCallback } from "react";
import { SocialFeed } from "../components/SocialFeed";
import { useDarkMode } from "../hooks/useDarkMode";
import { mockSocialPosts } from "../data/mockSocialFeed";
import type { SocialPost, SocialUser } from "../types/social";

const CURRENT_USER: SocialUser = {
  id: "current",
  name: "You",
  username: "@you",
  avatar:
    "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=100&h=100&fit=crop",
};

/**
 * Social Feed Page (Exercise 8)
 * Post cards with user info, content, images, like/comment/share
 * Comment threads, post creation form, infinite scroll placeholder
 */
export const SocialFeedPage = () => {
  const { toggleDarkMode } = useDarkMode();
  const [posts, setPosts] = useState<SocialPost[]>(mockSocialPosts);
  const [hasMore, setHasMore] = useState(true);
  const [isLoadingMore, setIsLoadingMore] = useState(false);

  const handleNewPost = useCallback((content: string) => {
    const newPost: SocialPost = {
      id: `p-${Date.now()}`,
      author: CURRENT_USER,
      content,
      createdAt: new Date().toISOString(),
      likes: 0,
      comments: [],
      isLiked: false,
    };
    setPosts((prev) => [newPost, ...prev]);
  }, []);

  const handleLike = useCallback((postId: string) => {
    setPosts((prev) =>
      prev.map((p) =>
        p.id === postId
          ? {
              ...p,
              likes: p.isLiked ? p.likes - 1 : p.likes + 1,
              isLiked: !p.isLiked,
            }
          : p
      )
    );
  }, []);

  const handleComment = useCallback((postId: string, content: string) => {
    const newComment = {
      id: `c-${Date.now()}`,
      author: CURRENT_USER,
      content,
      createdAt: new Date().toISOString(),
    };
    setPosts((prev) =>
      prev.map((p) =>
        p.id === postId
          ? { ...p, comments: [...p.comments, newComment] }
          : p
      )
    );
  }, []);

  const handleShare = useCallback((postId: string) => {
    setPosts((prev) =>
      prev.map((p) =>
        p.id === postId
          ? { ...p, shares: (p.shares ?? 0) + 1 }
          : p
      )
    );
  }, []);

  const handleLoadMore = useCallback(() => {
    if (isLoadingMore || !hasMore) return;
    setIsLoadingMore(true);
    // Simulate loading - in real app would fetch more posts
    setTimeout(() => {
      setHasMore(false);
      setIsLoadingMore(false);
    }, 1500);
  }, [isLoadingMore, hasMore]);

  return (
    <div className="min-h-screen bg-gray-100 dark:bg-gray-900 transition-colors duration-300">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 shadow-sm">
        <div className="px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between max-w-2xl mx-auto">
            <h1 className="text-xl font-bold text-gray-900 dark:text-white">
              Feed
            </h1>
            <button
              onClick={toggleDarkMode}
              className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
              aria-label="Toggle dark mode"
            >
              <svg
                className="w-5 h-5 text-gray-600 dark:text-gray-400"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"
                />
              </svg>
            </button>
          </div>
        </div>
      </header>

      {/* Feed */}
      <main className="py-6 px-4 sm:px-6 lg:px-8">
        <SocialFeed
          posts={posts}
          currentUser={CURRENT_USER}
          onNewPost={handleNewPost}
          onLike={handleLike}
          onComment={handleComment}
          onShare={handleShare}
          onLoadMore={handleLoadMore}
          hasMore={hasMore}
          isLoadingMore={isLoadingMore}
        />
      </main>
    </div>
  );
};

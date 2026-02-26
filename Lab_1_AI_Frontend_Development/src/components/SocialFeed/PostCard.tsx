import { useState } from "react";
import type { SocialPost, SocialComment } from "../../types/social";

function formatTimeAgo(dateStr: string): string {
  const date = new Date(dateStr);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);
  const diffDays = Math.floor(diffMs / 86400000);

  if (diffMins < 1) return "Just now";
  if (diffMins < 60) return `${diffMins}m ago`;
  if (diffHours < 24) return `${diffHours}h ago`;
  if (diffDays < 7) return `${diffDays}d ago`;
  return date.toLocaleDateString();
}

function getInitials(name: string): string {
  return name
    .split(" ")
    .map((w) => w[0])
    .join("")
    .toUpperCase()
    .slice(0, 2);
}

interface CommentItemProps {
  comment: SocialComment;
}

const CommentItem = ({ comment }: CommentItemProps) => (
  <div className="flex gap-3 py-3">
    {comment.author.avatar ? (
      <img
        src={comment.author.avatar}
        alt={comment.author.name}
        className="w-8 h-8 rounded-full flex-shrink-0 object-cover"
      />
    ) : (
      <div className="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-white text-xs font-semibold flex-shrink-0">
        {getInitials(comment.author.name)}
      </div>
    )}
    <div className="flex-1 min-w-0">
      <p className="text-sm">
        <span className="font-semibold text-gray-900 dark:text-white">
          {comment.author.name}
        </span>{" "}
        <span className="text-gray-600 dark:text-gray-400">
          {comment.content}
        </span>
      </p>
      <div className="flex items-center gap-4 mt-1">
        <span className="text-xs text-gray-500 dark:text-gray-500">
          {formatTimeAgo(comment.createdAt)}
        </span>
        {comment.likes !== undefined && comment.likes > 0 && (
          <span className="text-xs text-gray-500 dark:text-gray-500">
            {comment.likes} likes
          </span>
        )}
      </div>
    </div>
  </div>
);

export interface PostCardProps {
  post: SocialPost;
  onLike?: (postId: string) => void;
  onComment?: (postId: string, content: string) => void;
  onShare?: (postId: string) => void;
  className?: string;
}

export const PostCard = ({
  post,
  onLike,
  onComment,
  onShare,
  className = "",
}: PostCardProps) => {
  const [showComments, setShowComments] = useState(false);
  const [commentInput, setCommentInput] = useState("");

  const handleSubmitComment = (e: React.FormEvent) => {
    e.preventDefault();
    if (commentInput.trim() && onComment) {
      onComment(post.id, commentInput.trim());
      setCommentInput("");
      setShowComments(true);
    }
  };

  return (
    <article
      className={`
        bg-white dark:bg-gray-800 rounded-2xl shadow-sm
        border border-gray-200 dark:border-gray-700
        overflow-hidden transition-shadow hover:shadow-md
        ${className}
      `}
    >
      {/* User info header */}
      <div className="flex items-center gap-3 p-4">
        {post.author.avatar ? (
          <img
            src={post.author.avatar}
            alt={post.author.name}
            className="w-12 h-12 rounded-full object-cover ring-2 ring-gray-100 dark:ring-gray-700"
          />
        ) : (
          <div className="w-12 h-12 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-white font-semibold ring-2 ring-gray-100 dark:ring-gray-700">
            {getInitials(post.author.name)}
          </div>
        )}
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-gray-900 dark:text-white truncate">
            {post.author.name}
          </h3>
          <p className="text-sm text-gray-500 dark:text-gray-400 truncate">
            {post.author.username} · {formatTimeAgo(post.createdAt)}
          </p>
        </div>
        <button
          className="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          aria-label="More options"
        >
          <svg
            className="w-5 h-5 text-gray-500 dark:text-gray-400"
            fill="currentColor"
            viewBox="0 0 20 20"
          >
            <path d="M10 6a2 2 0 110-4 2 2 0 010 4zM10 12a2 2 0 110-4 2 2 0 010 4zM10 18a2 2 0 110-4 2 2 0 010 4z" />
          </svg>
        </button>
      </div>

      {/* Content */}
      <div className="px-4 pb-3">
        <p className="text-gray-800 dark:text-gray-200 whitespace-pre-wrap break-words">
          {post.content}
        </p>
      </div>

      {/* Images */}
      {post.images && post.images.length > 0 && (
        <div
          className={`
          grid gap-0.5 overflow-hidden
          ${post.images.length === 1 ? "grid-cols-1" : ""}
          ${post.images.length === 2 ? "grid-cols-2" : ""}
          ${post.images.length >= 3 ? "grid-cols-2" : ""}
        `}
        >
          {post.images.map((img, i) => (
            <div
              key={i}
              className={`relative aspect-video bg-gray-100 dark:bg-gray-700 ${
                post.images!.length === 3 && i === 0 ? "col-span-2" : ""
              }`}
            >
              <img
                src={img}
                alt=""
                className="w-full h-full object-cover"
              />
            </div>
          ))}
        </div>
      )}

      {/* Action bar */}
      <div className="flex items-center justify-between px-4 py-2 border-t border-gray-100 dark:border-gray-700">
        <button
          onClick={() => onLike?.(post.id)}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
            post.isLiked
              ? "text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20"
              : "text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700"
          }`}
          aria-label={post.isLiked ? "Unlike" : "Like"}
        >
          <svg
            className="w-5 h-5"
            fill={post.isLiked ? "currentColor" : "none"}
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
            />
          </svg>
          <span className="text-sm font-medium">{post.likes}</span>
        </button>

        <button
          onClick={() => setShowComments(!showComments)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          aria-label="Comments"
        >
          <svg
            className="w-5 h-5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
            />
          </svg>
          <span className="text-sm font-medium">{post.comments.length}</span>
        </button>

        <button
          onClick={() => onShare?.(post.id)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          aria-label="Share"
        >
          <svg
            className="w-5 h-5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z"
            />
          </svg>
          <span className="text-sm font-medium">{post.shares ?? 0}</span>
        </button>
      </div>

      {/* Comment threads */}
      {(showComments || post.comments.length > 0) && (
        <div className="px-4 pb-4 border-t border-gray-100 dark:border-gray-700">
          <div className="pt-3 space-y-0">
            {post.comments.map((comment) => (
              <CommentItem key={comment.id} comment={comment} />
            ))}
          </div>

          {/* Add comment form */}
          <form onSubmit={handleSubmitComment} className="pt-3">
            <div className="flex gap-2">
              <input
                type="text"
                value={commentInput}
                onChange={(e) => setCommentInput(e.target.value)}
                placeholder="Write a comment..."
                className="flex-1 px-4 py-2 rounded-full bg-gray-100 dark:bg-gray-700 border-0 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 text-sm focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                aria-label="Comment"
              />
              <button
                type="submit"
                disabled={!commentInput.trim()}
                className="px-4 py-2 rounded-full bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                Post
              </button>
            </div>
          </form>
        </div>
      )}
    </article>
  );
};

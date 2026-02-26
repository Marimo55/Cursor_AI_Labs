/**
 * Social Media Feed Types
 */

export interface SocialUser {
  id: string;
  name: string;
  username: string;
  avatar?: string;
}

export interface SocialComment {
  id: string;
  author: SocialUser;
  content: string;
  createdAt: string;
  likes?: number;
}

export interface SocialPost {
  id: string;
  author: SocialUser;
  content: string;
  images?: string[];
  createdAt: string;
  likes: number;
  comments: SocialComment[];
  shares?: number;
  isLiked?: boolean;
}

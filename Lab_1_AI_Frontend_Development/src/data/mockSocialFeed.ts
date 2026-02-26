import type { SocialPost } from "../types/social";

export const mockSocialPosts: SocialPost[] = [
  {
    id: "p1",
    author: {
      id: "u1",
      name: "Sarah Johnson",
      username: "@sarahj",
      avatar:
        "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop",
    },
    content:
      "Just shipped a new feature! 🚀 So excited to see how our users respond. The team worked incredibly hard on this one. #buildinpublic #shipping",
    images: [
      "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=800&h=400&fit=crop",
    ],
    createdAt: "2026-02-26T10:30:00Z",
    likes: 42,
    comments: [
      {
        id: "c1",
        author: {
          id: "u2",
          name: "Mike Chen",
          username: "@mikechen",
          avatar:
            "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop",
        },
        content: "Congrats! This looks amazing. Can't wait to try it out.",
        createdAt: "2026-02-26T11:15:00Z",
        likes: 5,
      },
      {
        id: "c2",
        author: {
          id: "u3",
          name: "Emma Davis",
          username: "@emmad",
        },
        content: "Well deserved! The attention to detail really shows. 👏",
        createdAt: "2026-02-26T12:00:00Z",
      },
    ],
    shares: 8,
    isLiked: false,
  },
  {
    id: "p2",
    author: {
      id: "u2",
      name: "Mike Chen",
      username: "@mikechen",
      avatar:
        "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop",
    },
    content:
      "Morning coffee and code. There's something special about early mornings before the world wakes up. ☕",
    images: [
      "https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=800&h=500&fit=crop",
      "https://images.unsplash.com/photo-1517694712202-14dd9538aa97?w=800&h=500&fit=crop",
    ],
    createdAt: "2026-02-26T07:45:00Z",
    likes: 128,
    comments: [
      {
        id: "c3",
        author: {
          id: "u1",
          name: "Sarah Johnson",
          username: "@sarahj",
        },
        content: "Same energy! Best time to get deep work done.",
        createdAt: "2026-02-26T08:20:00Z",
      },
    ],
    shares: 12,
    isLiked: true,
  },
  {
    id: "p3",
    author: {
      id: "u3",
      name: "Emma Davis",
      username: "@emmad",
      avatar:
        "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop",
    },
    content:
      "Excited to announce I'll be speaking at DevConf 2026! Topic: Building inclusive design systems. See you there! 🎤",
    createdAt: "2026-02-25T18:00:00Z",
    likes: 256,
    comments: [],
    shares: 34,
    isLiked: false,
  },
  {
    id: "p4",
    author: {
      id: "u4",
      name: "Alex Rodriguez",
      username: "@alexr",
      avatar:
        "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop",
    },
    content:
      "Weekend project: Built a tiny CLI tool for managing local dev environments. Open source soon! 🔧",
    images: [
      "https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=800&h=450&fit=crop",
    ],
    createdAt: "2026-02-25T14:30:00Z",
    likes: 89,
    comments: [
      {
        id: "c4",
        author: {
          id: "u2",
          name: "Mike Chen",
          username: "@mikechen",
        },
        content: "This would save me so much time. Looking forward to it!",
        createdAt: "2026-02-25T15:00:00Z",
      },
      {
        id: "c5",
        author: {
          id: "u1",
          name: "Sarah Johnson",
          username: "@sarahj",
        },
        content: "Love seeing people ship their side projects. Keep us posted!",
        createdAt: "2026-02-25T16:45:00Z",
      },
    ],
    shares: 5,
    isLiked: false,
  },
];

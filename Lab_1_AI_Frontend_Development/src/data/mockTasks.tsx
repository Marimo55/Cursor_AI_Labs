import type { Task, DashboardStats, SidebarItem } from "../types/task";

/**
 * Mock tasks data for dashboard
 */
export const mockTasks: Task[] = [
  {
    id: 1,
    title: "Design new landing page",
    description:
      "Create wireframes and mockups for the new product landing page with focus on conversion optimization.",
    status: "in-progress",
    priority: "high",
    category: "design",
    assignee: {
      name: "Sarah Johnson",
      avatar:
        "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop",
    },
    dueDate: "2026-02-25",
    progress: 65,
    tags: ["UI", "Landing", "Marketing"],
    comments: 8,
    attachments: 3,
  },
  {
    id: 2,
    title: "Implement authentication flow",
    description:
      "Build secure login, registration, and password reset functionality with JWT tokens.",
    status: "in-progress",
    priority: "urgent",
    category: "development",
    assignee: {
      name: "Mike Chen",
      avatar:
        "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop",
    },
    dueDate: "2026-02-20",
    progress: 80,
    tags: ["Backend", "Security", "API"],
    comments: 12,
    attachments: 5,
  },
  {
    id: 3,
    title: "Q1 Marketing campaign strategy",
    description:
      "Develop comprehensive marketing strategy for Q1 2026 including social media, email, and content plans.",
    status: "review",
    priority: "medium",
    category: "marketing",
    assignee: {
      name: "Emma Davis",
      avatar:
        "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop",
    },
    dueDate: "2026-02-28",
    progress: 90,
    tags: ["Strategy", "Social Media", "Content"],
    comments: 15,
    attachments: 8,
  },
  {
    id: 4,
    title: "Fix mobile responsive issues",
    description:
      "Resolve layout problems on mobile devices for product detail pages and checkout flow.",
    status: "todo",
    priority: "high",
    category: "development",
    assignee: {
      name: "Alex Rodriguez",
    },
    dueDate: "2026-02-22",
    progress: 0,
    tags: ["Frontend", "Mobile", "Bug"],
    comments: 5,
    attachments: 2,
  },
  {
    id: 5,
    title: "User research interviews",
    description:
      "Conduct 10 user interviews to gather feedback on new feature set and user experience improvements.",
    status: "in-progress",
    priority: "medium",
    category: "research",
    assignee: {
      name: "Lisa Wong",
      avatar:
        "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?w=100&h=100&fit=crop",
    },
    dueDate: "2026-03-05",
    progress: 40,
    tags: ["UX", "Research", "Feedback"],
    comments: 6,
    attachments: 1,
  },
  {
    id: 6,
    title: "Database optimization",
    description:
      "Optimize database queries and add proper indexing to improve application performance.",
    status: "completed",
    priority: "high",
    category: "development",
    assignee: {
      name: "David Kim",
      avatar:
        "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop",
    },
    dueDate: "2026-02-15",
    progress: 100,
    tags: ["Backend", "Performance", "Database"],
    comments: 10,
    attachments: 4,
  },
  {
    id: 7,
    title: "Weekly team standup",
    description:
      "Regular weekly sync meeting to discuss progress, blockers, and upcoming tasks.",
    status: "todo",
    priority: "low",
    category: "meeting",
    dueDate: "2026-02-19",
    progress: 0,
    tags: ["Meeting", "Team"],
    comments: 2,
    attachments: 0,
  },
  {
    id: 8,
    title: "Update documentation",
    description:
      "Update API documentation with new endpoints and improve code examples.",
    status: "todo",
    priority: "medium",
    category: "development",
    assignee: {
      name: "Chris Taylor",
    },
    dueDate: "2026-02-27",
    progress: 20,
    tags: ["Documentation", "API"],
    comments: 3,
    attachments: 1,
  },
];

/**
 * Mock dashboard statistics
 */
export const mockDashboardStats: DashboardStats = {
  totalTasks: 24,
  completedTasks: 18,
  inProgressTasks: 5,
  overdueTasks: 2,
  completionRate: 75,
  activeProjects: 6,
};

/**
 * Mock sidebar navigation items
 */
export const mockSidebarItems: SidebarItem[] = [
  {
    id: "dashboard",
    label: "Dashboard",
    href: "#dashboard",
    active: true,
    icon: (
      <svg fill="currentColor" viewBox="0 0 20 20">
        <path d="M3 4a1 1 0 011-1h12a1 1 0 011 1v2a1 1 0 01-1 1H4a1 1 0 01-1-1V4zM3 10a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H4a1 1 0 01-1-1v-6zM14 9a1 1 0 00-1 1v6a1 1 0 001 1h2a1 1 0 001-1v-6a1 1 0 00-1-1h-2z" />
      </svg>
    ),
  },
  {
    id: "tasks",
    label: "My Tasks",
    href: "#tasks",
    badge: 12,
    icon: (
      <svg fill="currentColor" viewBox="0 0 20 20">
        <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z" />
        <path
          fillRule="evenodd"
          d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z"
          clipRule="evenodd"
        />
      </svg>
    ),
  },
  {
    id: "projects",
    label: "Projects",
    href: "#projects",
    badge: 6,
    icon: (
      <svg fill="currentColor" viewBox="0 0 20 20">
        <path d="M7 3a1 1 0 000 2h6a1 1 0 100-2H7zM4 7a1 1 0 011-1h10a1 1 0 110 2H5a1 1 0 01-1-1zM2 11a2 2 0 012-2h12a2 2 0 012 2v4a2 2 0 01-2 2H4a2 2 0 01-2-2v-4z" />
      </svg>
    ),
  },
  {
    id: "calendar",
    label: "Calendar",
    href: "#calendar",
    icon: (
      <svg fill="currentColor" viewBox="0 0 20 20">
        <path
          fillRule="evenodd"
          d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z"
          clipRule="evenodd"
        />
      </svg>
    ),
  },
  {
    id: "team",
    label: "Team",
    href: "#team",
    icon: (
      <svg fill="currentColor" viewBox="0 0 20 20">
        <path d="M9 6a3 3 0 11-6 0 3 3 0 016 0zM17 6a3 3 0 11-6 0 3 3 0 016 0zM12.93 17c.046-.327.07-.66.07-1a6.97 6.97 0 00-1.5-4.33A5 5 0 0119 16v1h-6.07zM6 11a5 5 0 015 5v1H1v-1a5 5 0 015-5z" />
      </svg>
    ),
  },
  {
    id: "analytics",
    label: "Analytics",
    href: "#analytics",
    icon: (
      <svg fill="currentColor" viewBox="0 0 20 20">
        <path d="M2 11a1 1 0 011-1h2a1 1 0 011 1v5a1 1 0 01-1 1H3a1 1 0 01-1-1v-5zM8 7a1 1 0 011-1h2a1 1 0 011 1v9a1 1 0 01-1 1H9a1 1 0 01-1-1V7zM14 4a1 1 0 011-1h2a1 1 0 011 1v12a1 1 0 01-1 1h-2a1 1 0 01-1-1V4z" />
      </svg>
    ),
  },
  {
    id: "settings",
    label: "Settings",
    href: "#settings",
    icon: (
      <svg fill="currentColor" viewBox="0 0 20 20">
        <path
          fillRule="evenodd"
          d="M11.49 3.17c-.38-1.56-2.6-1.56-2.98 0a1.532 1.532 0 01-2.286.948c-1.372-.836-2.942.734-2.106 2.106.54.886.061 2.042-.947 2.287-1.561.379-1.561 2.6 0 2.978a1.532 1.532 0 01.947 2.287c-.836 1.372.734 2.942 2.106 2.106a1.532 1.532 0 012.287.947c.379 1.561 2.6 1.561 2.978 0a1.533 1.533 0 012.287-.947c1.372.836 2.942-.734 2.106-2.106a1.533 1.533 0 01.947-2.287c1.561-.379 1.561-2.6 0-2.978a1.532 1.532 0 01-.947-2.287c.836-1.372-.734-2.942-2.106-2.106a1.532 1.532 0 01-2.287-.947zM10 13a3 3 0 100-6 3 3 0 000 6z"
          clipRule="evenodd"
        />
      </svg>
    ),
  },
];

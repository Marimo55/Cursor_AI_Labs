import type { Task } from "../types/task";

/**
 * Mock tasks for Kanban board (Todo, In Progress, Done)
 */
export const mockKanbanTasks: Task[] = [
  {
    id: "k1",
    title: "Design new landing page",
    description:
      "Create wireframes and mockups for the new product landing page.",
    status: "todo",
    priority: "high",
    category: "design",
    assignee: { name: "Sarah Johnson" },
    dueDate: "2026-03-05",
  },
  {
    id: "k2",
    title: "Fix mobile responsive issues",
    description: "Resolve layout problems on mobile devices.",
    status: "todo",
    priority: "urgent",
    category: "development",
    assignee: { name: "Alex Rodriguez" },
    dueDate: "2026-02-28",
  },
  {
    id: "k3",
    title: "Weekly team standup",
    description: "Regular weekly sync meeting.",
    status: "todo",
    priority: "low",
    category: "meeting",
    dueDate: "2026-02-27",
  },
  {
    id: "k4",
    title: "Implement authentication flow",
    description: "Build secure login and registration with JWT.",
    status: "in-progress",
    priority: "urgent",
    category: "development",
    assignee: {
      name: "Mike Chen",
      avatar:
        "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop",
    },
    dueDate: "2026-03-01",
    progress: 80,
  },
  {
    id: "k5",
    title: "Q1 Marketing campaign strategy",
    description: "Develop comprehensive marketing strategy for Q1 2026.",
    status: "review",
    priority: "medium",
    category: "marketing",
    assignee: {
      name: "Emma Davis",
      avatar:
        "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop",
    },
    dueDate: "2026-03-10",
    progress: 90,
  },
  {
    id: "k6",
    title: "User research interviews",
    description: "Conduct 10 user interviews for feedback.",
    status: "in-progress",
    priority: "medium",
    category: "research",
    assignee: { name: "Lisa Wong" },
    dueDate: "2026-03-15",
    progress: 40,
  },
  {
    id: "k7",
    title: "Database optimization",
    description: "Optimize queries and add proper indexing.",
    status: "completed",
    priority: "high",
    category: "development",
    assignee: {
      name: "David Kim",
      avatar:
        "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop",
    },
    dueDate: "2026-02-20",
    progress: 100,
  },
  {
    id: "k8",
    title: "Update API documentation",
    description: "Update docs with new endpoints.",
    status: "completed",
    priority: "medium",
    category: "development",
    assignee: { name: "Chris Taylor" },
    dueDate: "2026-02-25",
  },
];

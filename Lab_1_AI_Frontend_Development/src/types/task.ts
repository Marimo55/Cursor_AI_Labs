/**
 * Task Management Types
 * TypeScript interfaces for task dashboard
 */

/**
 * Task priority levels
 */
export type TaskPriority = 'low' | 'medium' | 'high' | 'urgent';

/**
 * Task status
 */
export type TaskStatus = 'todo' | 'in-progress' | 'review' | 'completed';

/**
 * Task category
 */
export type TaskCategory = 'development' | 'design' | 'marketing' | 'research' | 'meeting' | 'other';

/**
 * Task interface
 */
export interface Task {
  id: string | number;
  title: string;
  description: string;
  status: TaskStatus;
  priority: TaskPriority;
  category: TaskCategory;
  assignee?: {
    name: string;
    avatar?: string;
  };
  dueDate: string;
  progress?: number; // 0-100
  tags?: string[];
  comments?: number;
  attachments?: number;
}

/**
 * Dashboard statistics
 */
export interface DashboardStats {
  totalTasks: number;
  completedTasks: number;
  inProgressTasks: number;
  overdueTasks: number;
  completionRate: number;
  activeProjects: number;
}

/**
 * Props for TaskCard component
 */
export interface TaskCardProps {
  task: Task;
  onStatusChange?: (taskId: string | number, newStatus: TaskStatus) => void;
  onEdit?: (task: Task) => void;
  onDelete?: (taskId: string | number) => void;
  className?: string;
}

/**
 * Props for StatCard component
 */
export interface StatCardProps {
  title: string;
  value: string | number;
  change?: number; // Percentage change
  icon: React.ReactNode;
  color?: 'blue' | 'green' | 'yellow' | 'red' | 'purple';
  trend?: 'up' | 'down' | 'neutral';
  className?: string;
}

/**
 * Sidebar navigation item
 */
export interface SidebarItem {
  id: string;
  label: string;
  icon: React.ReactNode;
  href: string;
  badge?: string | number;
  active?: boolean;
}

/**
 * Kanban column identifiers
 */
export type KanbanColumnId = 'todo' | 'in-progress' | 'done';

/**
 * Maps Task status to Kanban column
 */
export const TASK_STATUS_TO_KANBAN: Record<TaskStatus, KanbanColumnId> = {
  todo: 'todo',
  'in-progress': 'in-progress',
  review: 'in-progress',
  completed: 'done',
};

/**
 * Props for Kanban task card
 */
export interface KanbanTaskCardProps {
  task: Task;
  isDragging?: boolean;
  onDragStart?: (e: React.DragEvent, taskId: string | number) => void;
  onDragEnd?: (e: React.DragEvent) => void;
  className?: string;
}


import type { KanbanTaskCardProps, TaskPriority } from "../../types/task";

/**
 * KanbanTaskCard Component
 * Compact task card for Kanban board with assignee, due date, and priority
 * Includes drag-and-drop placeholder handlers
 */
export const KanbanTaskCard = ({
  task,
  isDragging = false,
  onDragStart,
  onDragEnd,
  className = "",
}: KanbanTaskCardProps) => {
  const priorityColors: Record<TaskPriority, string> = {
    low: "bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-300",
    medium: "bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-300",
    high: "bg-yellow-100 text-yellow-700 dark:bg-yellow-900 dark:text-yellow-300",
    urgent: "bg-red-100 text-red-700 dark:bg-red-900 dark:text-red-300",
  };

  const getInitials = (name: string) =>
    name
      .split(" ")
      .map((word) => word[0])
      .join("")
      .toUpperCase()
      .slice(0, 2);

  const isOverdue =
    new Date(task.dueDate) < new Date() && task.status !== "completed";

  const handleDragStart = (e: React.DragEvent) => {
    e.dataTransfer.setData("text/plain", String(task.id));
    e.dataTransfer.effectAllowed = "move";
    onDragStart?.(e, task.id);
  };

  return (
    <article
      draggable
      onDragStart={handleDragStart}
      onDragEnd={onDragEnd}
      data-task-id={task.id}
      data-draggable="true"
      className={`
        bg-white dark:bg-gray-800 rounded-lg shadow-sm
        border border-gray-200 dark:border-gray-700
        p-4 transition-all duration-200
        hover:shadow-md cursor-grab active:cursor-grabbing
        ${isDragging ? "opacity-50 scale-95" : ""}
        ${className}
      `}
      role="article"
      aria-label={`Task: ${task.title}`}
    >
      {/* Priority label */}
      <div className="flex items-center justify-between mb-2">
        <span
          className={`px-2 py-0.5 text-xs font-semibold rounded-full ${
            priorityColors[task.priority]
          }`}
        >
          {task.priority.charAt(0).toUpperCase() + task.priority.slice(1)}
        </span>
      </div>

      {/* Title */}
      <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-2 line-clamp-2">
        {task.title}
      </h3>

      {/* Description (optional, truncated) */}
      {task.description && (
        <p className="text-xs text-gray-600 dark:text-gray-400 mb-3 line-clamp-2">
          {task.description}
        </p>
      )}

      {/* Footer: Assignee & Due date */}
      <div className="flex items-center justify-between pt-3 border-t border-gray-100 dark:border-gray-700">
        <div className="flex items-center gap-2 min-w-0">
          {task.assignee ? (
            <>
              {task.assignee.avatar ? (
                <img
                  src={task.assignee.avatar}
                  alt={task.assignee.name}
                  className="w-6 h-6 rounded-full flex-shrink-0 border border-gray-200 dark:border-gray-600"
                />
              ) : (
                <div className="w-6 h-6 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-[10px] font-semibold flex-shrink-0">
                  {getInitials(task.assignee.name)}
                </div>
              )}
              <span className="text-xs font-medium text-gray-700 dark:text-gray-300 truncate">
                {task.assignee.name}
              </span>
            </>
          ) : (
            <span className="text-xs text-gray-500 dark:text-gray-400 italic">
              Unassigned
            </span>
          )}
        </div>

        <div
          className={`text-xs font-medium flex-shrink-0 ml-2 ${
            isOverdue
              ? "text-red-600 dark:text-red-400"
              : "text-gray-600 dark:text-gray-400"
          }`}
        >
          {new Date(task.dueDate).toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
          })}
        </div>
      </div>
    </article>
  );
};

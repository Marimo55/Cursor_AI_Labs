import type { KanbanColumnId } from "../../types/task";
import { KanbanTaskCard } from "./KanbanTaskCard";
import type { Task } from "../../types/task";

export interface KanbanColumnProps {
  id: KanbanColumnId;
  title: string;
  tasks: Task[];
  isDropTarget?: boolean;
  onDrop?: (e: React.DragEvent, columnId: KanbanColumnId) => void;
  onDragOver?: (e: React.DragEvent) => void;
  onDragLeave?: (e: React.DragEvent) => void;
  onTaskDragStart?: (e: React.DragEvent, taskId: string | number) => void;
  onTaskDragEnd?: (e: React.DragEvent) => void;
  className?: string;
}

/**
 * KanbanColumn Component
 * Column container with drop zone placeholder for drag-and-drop
 */
export const KanbanColumn = ({
  id,
  title,
  tasks,
  isDropTarget = false,
  onDrop,
  onDragOver,
  onDragLeave,
  onTaskDragStart,
  onTaskDragEnd,
  className = "",
}: KanbanColumnProps) => {
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = "move";
    onDragOver?.(e);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    onDrop?.(e, id);
  };

  return (
    <section
      data-column-id={id}
      data-drop-zone="true"
      onDragOver={handleDragOver}
      onDrop={handleDrop}
      onDragLeave={onDragLeave}
      className={`
        flex flex-col min-w-[280px] max-w-[320px]
        bg-gray-100 dark:bg-gray-800/50 rounded-xl
        border-2 border-dashed transition-colors duration-200
        ${
          isDropTarget
            ? "border-blue-500 dark:border-blue-400 bg-blue-50/50 dark:bg-blue-900/20"
            : "border-gray-200 dark:border-gray-700"
        }
        ${className}
      `}
      aria-label={`${title} column`}
    >
      {/* Column header */}
      <div className="p-4 border-b border-gray-200 dark:border-gray-700">
        <h2 className="text-lg font-bold text-gray-900 dark:text-white">
          {title}
        </h2>
        <span className="text-sm text-gray-600 dark:text-gray-400">
          {tasks.length} {tasks.length === 1 ? "task" : "tasks"}
        </span>
      </div>

      {/* Task cards container */}
      <div className="flex-1 p-3 space-y-3 overflow-y-auto min-h-[200px]">
        {tasks.map((task) => (
          <KanbanTaskCard
            key={task.id}
            task={task}
            onDragStart={onTaskDragStart}
            onDragEnd={onTaskDragEnd}
          />
        ))}
      </div>
    </section>
  );
};

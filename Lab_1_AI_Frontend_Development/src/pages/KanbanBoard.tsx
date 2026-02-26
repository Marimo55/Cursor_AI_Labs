import { useState } from "react";
import { KanbanBoard as KanbanBoardComponent } from "../components/Kanban";
import { useDarkMode } from "../hooks/useDarkMode";
import { mockKanbanTasks } from "../data/mockKanbanTasks";
import type { Task, KanbanColumnId } from "../types/task";

const COLUMN_TO_STATUS: Record<
  KanbanColumnId,
  Task["status"]
> = {
  todo: "todo",
  "in-progress": "in-progress",
  done: "completed",
};

/**
 * Kanban Board Page (Exercise 7)
 * Three-column board with Todo, In Progress, Done
 * Task cards with assignees, due dates, priority labels
 * Drag-and-drop placeholders with dark mode support
 */
export const KanbanBoardPage = () => {
  const { isDarkMode, toggleDarkMode } = useDarkMode();
  const [tasks, setTasks] = useState<Task[]>(mockKanbanTasks);

  const handleTaskMove = (taskId: string | number, newColumnId: KanbanColumnId) => {
    const newStatus = COLUMN_TO_STATUS[newColumnId];
    setTasks((prev) =>
      prev.map((t) =>
        t.id === taskId ? { ...t, status: newStatus } : t
      )
    );
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 transition-colors duration-300">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 shadow-sm">
        <div className="px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
                Kanban Board
              </h1>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Drag tasks between columns to update status
              </p>
            </div>

            <button
              onClick={toggleDarkMode}
              className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
              aria-label={
                isDarkMode ? "Switch to light mode" : "Switch to dark mode"
              }
            >
              {isDarkMode ? (
                <svg
                  className="w-5 h-5 text-yellow-500"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path
                    fillRule="evenodd"
                    d="M10 2a1 1 0 011 1v1a1 1 0 11-2 0V3a1 1 0 011-1zm4 8a4 4 0 11-8 0 4 4 0 018 0zm-.464 4.95l.707.707a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414zm2.12-10.607a1 1 0 010 1.414l-.706.707a1 1 0 11-1.414-1.414l.707-.707a1 1 0 011.414 0zM17 11a1 1 0 100-2h-1a1 1 0 100 2h1zm-7 4a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.05 6.464A1 1 0 106.465 5.05l-.708-.707a1 1 0 00-1.414 1.414l.707.707zm1.414 8.486l-.707.707a1 1 0 01-1.414-1.414l.707-.707a1 1 0 011.414 1.414zM4 11a1 1 0 100-2H3a1 1 0 000 2h1z"
                    clipRule="evenodd"
                  />
                </svg>
              ) : (
                <svg
                  className="w-5 h-5 text-gray-600"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path d="M17.293 13.293A8 8 0 016.707 2.707a8.001 8.001 0 1010.586 10.586z" />
                </svg>
              )}
            </button>
          </div>
        </div>
      </header>

      {/* Kanban Board */}
      <main className="p-4 sm:p-6 lg:p-8">
        <KanbanBoardComponent
          tasks={tasks}
          onTaskMove={handleTaskMove}
        />
      </main>
    </div>
  );
};

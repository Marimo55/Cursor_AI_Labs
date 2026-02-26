import { useState, useRef, useCallback } from "react";
import { useDarkMode } from "../../hooks/useDarkMode";

type TabId = "profile" | "notifications" | "privacy" | "appearance";

interface Tab {
  id: TabId;
  label: string;
  icon: React.ReactNode;
}

const tabs: Tab[] = [
  {
    id: "profile",
    label: "Profile",
    icon: (
      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
      </svg>
    ),
  },
  {
    id: "notifications",
    label: "Notifications",
    icon: (
      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
      </svg>
    ),
  },
  {
    id: "privacy",
    label: "Privacy",
    icon: (
      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
      </svg>
    ),
  },
  {
    id: "appearance",
    label: "Appearance",
    icon: (
      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01" />
      </svg>
    ),
  },
];

interface ToggleProps {
  id: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  label: string;
  description?: string;
}

const Toggle = ({ id, checked, onChange, label, description }: ToggleProps) => (
  <div className="flex items-center justify-between gap-4 py-3">
    <div className="flex-1">
      <label htmlFor={id} className="text-sm font-medium text-gray-900 dark:text-white cursor-pointer">
        {label}
      </label>
      {description && (
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-0.5">{description}</p>
      )}
    </div>
    <button
      id={id}
      role="switch"
      aria-checked={checked}
      aria-label={`${label}: ${checked ? "on" : "off"}`}
      onClick={() => onChange(!checked)}
      className={`
        relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent
        transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
        dark:focus:ring-offset-gray-900
        ${checked ? "bg-blue-600" : "bg-gray-200 dark:bg-gray-600"}
      `}
    >
      <span
        className={`
          pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0
          transition duration-200 ease-in-out
          ${checked ? "translate-x-5" : "translate-x-1"}
        `}
      />
    </button>
  </div>
);

interface FormFieldProps {
  id: string;
  label: string;
  type?: "text" | "email" | "textarea";
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  rows?: number;
}

const FormField = ({
  id,
  label,
  type = "text",
  value,
  onChange,
  placeholder,
  rows = 3,
}: FormFieldProps) => (
  <div className="space-y-2">
    <label htmlFor={id} className="block text-sm font-medium text-gray-900 dark:text-white">
      {label}
    </label>
    {type === "textarea" ? (
      <textarea
        id={id}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        rows={rows}
        className="
          block w-full rounded-lg border border-gray-300 dark:border-gray-600
          bg-white dark:bg-gray-700 px-4 py-2.5 text-gray-900 dark:text-white
          placeholder-gray-500 dark:placeholder-gray-400
          focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 focus:outline-none
          transition-colors duration-200
        "
      />
    ) : (
      <input
        id={id}
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="
          block w-full rounded-lg border border-gray-300 dark:border-gray-600
          bg-white dark:bg-gray-700 px-4 py-2.5 text-gray-900 dark:text-white
          placeholder-gray-500 dark:placeholder-gray-400
          focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 focus:outline-none
          transition-colors duration-200
        "
      />
    )}
  </div>
);

interface SelectFieldProps {
  id: string;
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: { value: string; label: string }[];
}

const SelectField = ({ id, label, value, onChange, options }: SelectFieldProps) => (
  <div className="space-y-2">
    <label htmlFor={id} className="block text-sm font-medium text-gray-900 dark:text-white">
      {label}
    </label>
    <select
      id={id}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="
        block w-full rounded-lg border border-gray-300 dark:border-gray-600
        bg-white dark:bg-gray-700 px-4 py-2.5 text-gray-900 dark:text-white
        focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 focus:outline-none
        transition-colors duration-200
      "
      aria-label={label}
    >
      {options.map((opt) => (
        <option key={opt.value} value={opt.value}>
          {opt.label}
        </option>
      ))}
    </select>
  </div>
);

interface SettingsPanelProps {
  /** When true, renders without outer page wrapper for embedding in Dashboard */
  embedded?: boolean;
}

export const SettingsPanel = ({ embedded = false }: SettingsPanelProps) => {
  const [activeTab, setActiveTab] = useState<TabId>("profile");
  const tabListRef = useRef<HTMLDivElement>(null);

  // Profile state
  const [displayName, setDisplayName] = useState("Sarah Johnson");
  const [email, setEmail] = useState("sarah@example.com");
  const [bio, setBio] = useState("Product designer and developer.");

  // Notifications state
  const [emailNotifications, setEmailNotifications] = useState(true);
  const [pushNotifications, setPushNotifications] = useState(false);
  const [marketingEmails, setMarketingEmails] = useState(false);

  // Privacy state
  const [profileVisibility, setProfileVisibility] = useState("public");
  const [showActivity, setShowActivity] = useState(true);
  const [twoFactorAuth, setTwoFactorAuth] = useState(false);

  // Appearance state
  const { isDarkMode, toggleDarkMode } = useDarkMode();
  const [accentColor, setAccentColor] = useState("blue");
  const [fontSize, setFontSize] = useState("medium");

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent, index: number) => {
      if (e.key === "ArrowRight" && index < tabs.length - 1) {
        e.preventDefault();
        setActiveTab(tabs[index + 1].id);
        (tabListRef.current?.children[index + 1] as HTMLButtonElement)?.focus();
      } else if (e.key === "ArrowLeft" && index > 0) {
        e.preventDefault();
        setActiveTab(tabs[index - 1].id);
        (tabListRef.current?.children[index - 1] as HTMLButtonElement)?.focus();
      } else if (e.key === "Home") {
        e.preventDefault();
        setActiveTab(tabs[0].id);
        (tabListRef.current?.children[0] as HTMLButtonElement)?.focus();
      } else if (e.key === "End") {
        e.preventDefault();
        setActiveTab(tabs[tabs.length - 1].id);
        (tabListRef.current?.children[tabs.length - 1] as HTMLButtonElement)?.focus();
      }
    },
    []
  );

  const handleSave = (tab: TabId) => {
    console.log(`Saved ${tab} settings`);
    // In a real app, you'd persist these values
  };

  const content = (
    <div>
      {!embedded && (
        <header className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
            Settings
          </h1>
          <p className="mt-1 text-gray-600 dark:text-gray-400">
            Manage your account preferences and application settings
          </p>
        </header>
      )}

      {/* Tabs + Content */}
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md border border-gray-200 dark:border-gray-700 overflow-hidden">
          {/* Tab List - Responsive: horizontal on md+, vertical on mobile */}
          <div
            ref={tabListRef}
            role="tablist"
            aria-label="Settings categories"
            className="
              flex flex-col sm:flex-row border-b border-gray-200 dark:border-gray-700
              overflow-x-auto sm:overflow-visible
            "
          >
            {tabs.map((tab, index) => (
              <button
                key={tab.id}
                role="tab"
                aria-selected={activeTab === tab.id}
                aria-controls={`panel-${tab.id}`}
                id={`tab-${tab.id}`}
                tabIndex={activeTab === tab.id ? 0 : -1}
                onKeyDown={(e) => handleKeyDown(e, index)}
                onClick={() => setActiveTab(tab.id)}
                className={`
                  flex items-center gap-2 px-6 py-4 text-sm font-medium whitespace-nowrap
                  transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-inset focus:ring-blue-500
                  ${
                    activeTab === tab.id
                      ? "text-blue-600 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400 bg-blue-50/50 dark:bg-blue-900/20"
                      : "text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-gray-700/50"
                  }
                `}
              >
                {tab.icon}
                {tab.label}
              </button>
            ))}
          </div>

          {/* Tab Panels */}
          <div className="p-6 sm:p-8">
            {/* Profile Panel */}
            <div
              role="tabpanel"
              id="panel-profile"
              aria-labelledby="tab-profile"
              hidden={activeTab !== "profile"}
              className="space-y-6"
            >
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Profile Information
              </h2>
              <div className="space-y-4">
                <FormField
                  id="displayName"
                  label="Display Name"
                  value={displayName}
                  onChange={setDisplayName}
                  placeholder="Enter your name"
                />
                <FormField
                  id="email"
                  label="Email Address"
                  type="email"
                  value={email}
                  onChange={setEmail}
                  placeholder="you@example.com"
                />
                <FormField
                  id="bio"
                  label="Bio"
                  type="textarea"
                  value={bio}
                  onChange={setBio}
                  placeholder="Tell us about yourself"
                  rows={4}
                />
              </div>
              <button
                onClick={() => handleSave("profile")}
                className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:focus:ring-offset-gray-800"
              >
                Save Profile
              </button>
            </div>

            {/* Notifications Panel */}
            <div
              role="tabpanel"
              id="panel-notifications"
              aria-labelledby="tab-notifications"
              hidden={activeTab !== "notifications"}
              className="space-y-6"
            >
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Notification Preferences
              </h2>
              <div className="divide-y divide-gray-200 dark:divide-gray-700 space-y-0">
                <Toggle
                  id="emailNotifications"
                  checked={emailNotifications}
                  onChange={setEmailNotifications}
                  label="Email notifications"
                  description="Receive email updates about your account"
                />
                <Toggle
                  id="pushNotifications"
                  checked={pushNotifications}
                  onChange={setPushNotifications}
                  label="Push notifications"
                  description="Get notified in your browser"
                />
                <Toggle
                  id="marketingEmails"
                  checked={marketingEmails}
                  onChange={setMarketingEmails}
                  label="Marketing emails"
                  description="Receive tips, updates, and offers"
                />
              </div>
              <button
                onClick={() => handleSave("notifications")}
                className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:focus:ring-offset-gray-800"
              >
                Save Preferences
              </button>
            </div>

            {/* Privacy Panel */}
            <div
              role="tabpanel"
              id="panel-privacy"
              aria-labelledby="tab-privacy"
              hidden={activeTab !== "privacy"}
              className="space-y-6"
            >
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Privacy Settings
              </h2>
              <div className="space-y-4">
                <SelectField
                  id="profileVisibility"
                  label="Profile visibility"
                  value={profileVisibility}
                  onChange={setProfileVisibility}
                  options={[
                    { value: "public", label: "Public" },
                    { value: "connections", label: "Connections only" },
                    { value: "private", label: "Private" },
                  ]}
                />
                <div className="divide-y divide-gray-200 dark:divide-gray-700">
                  <Toggle
                    id="showActivity"
                    checked={showActivity}
                    onChange={setShowActivity}
                    label="Show activity status"
                    description="Let others see when you're online"
                  />
                  <Toggle
                    id="twoFactorAuth"
                    checked={twoFactorAuth}
                    onChange={setTwoFactorAuth}
                    label="Two-factor authentication"
                    description="Add an extra layer of security"
                  />
                </div>
              </div>
              <button
                onClick={() => handleSave("privacy")}
                className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:focus:ring-offset-gray-800"
              >
                Save Privacy Settings
              </button>
            </div>

            {/* Appearance Panel */}
            <div
              role="tabpanel"
              id="panel-appearance"
              aria-labelledby="tab-appearance"
              hidden={activeTab !== "appearance"}
              className="space-y-6"
            >
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Appearance
              </h2>
              <div className="space-y-4">
                <Toggle
                  id="darkMode"
                  checked={isDarkMode}
                  onChange={toggleDarkMode}
                  label="Dark mode"
                  description="Use dark theme across the application"
                />
                <SelectField
                  id="accentColor"
                  label="Accent color"
                  value={accentColor}
                  onChange={setAccentColor}
                  options={[
                    { value: "blue", label: "Blue" },
                    { value: "green", label: "Green" },
                    { value: "purple", label: "Purple" },
                    { value: "orange", label: "Orange" },
                  ]}
                />
                <SelectField
                  id="fontSize"
                  label="Font size"
                  value={fontSize}
                  onChange={setFontSize}
                  options={[
                    { value: "small", label: "Small" },
                    { value: "medium", label: "Medium" },
                    { value: "large", label: "Large" },
                  ]}
                />
              </div>
              <button
                onClick={() => handleSave("appearance")}
                className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:focus:ring-offset-gray-800"
              >
                Save Appearance
              </button>
            </div>
          </div>
        </div>
    </div>
  );

  if (embedded) {
    return <div className="w-full">{content}</div>;
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 transition-colors duration-300">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {content}
      </div>
    </div>
  );
};

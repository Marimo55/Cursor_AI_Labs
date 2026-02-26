/**
 * Navigation Types
 * TypeScript interfaces for navigation components
 */

/**
 * Navigation menu item
 */
export interface NavMenuItem {
  id: string;
  label: string;
  href: string;
  icon?: React.ReactNode;
  badge?: string | number;
  disabled?: boolean;
}

/**
 * User profile data
 */
export interface UserProfile {
  id: string | number;
  name: string;
  email: string;
  avatar?: string;
  role?: string;
}

/**
 * User dropdown menu item
 */
export interface UserDropdownItem {
  id: string;
  label: string;
  href?: string;
  icon?: React.ReactNode;
  onClick?: () => void;
  divider?: boolean;
  danger?: boolean;
}

/**
 * Props for Navbar component
 */
export interface NavbarProps {
  logo?: React.ReactNode;
  menuItems?: NavMenuItem[];
  user?: UserProfile | null;
  onSearch?: (query: string) => void;
  onLogoClick?: () => void;
  className?: string;
  showSearch?: boolean;
}

/**
 * Props for MobileMenu component
 */
export interface MobileMenuProps {
  isOpen: boolean;
  menuItems: NavMenuItem[];
  onClose: () => void;
  user?: UserProfile | null;
}

/**
 * Props for UserDropdown component
 */
export interface UserDropdownProps {
  user: UserProfile;
  dropdownItems?: UserDropdownItem[];
  onLogout?: () => void;
  className?: string;
}

import { useState } from 'react';
import { Navbar } from '../components/layout';
import { mockMenuItems, mockUser } from '../data/mockNavigation';

/**
 * NavbarDemo Page
 * Demonstrates the Navbar component with all features
 * Includes sticky scroll behavior, search, user dropdown, and mobile menu
 */
export const NavbarDemo = () => {
  const [searchResults, setSearchResults] = useState<string | null>(null);

  const handleSearch = (query: string) => {
    console.log('Search query:', query);
    setSearchResults(`Showing results for: "${query}"`);
    
    // Clear after 3 seconds
    setTimeout(() => {
      setSearchResults(null);
    }, 3000);
  };

  const handleLogoClick = () => {
    console.log('Logo clicked');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-gray-50">
      {/* Navbar Component */}
      <Navbar
        menuItems={mockMenuItems}
        user={mockUser}
        onSearch={handleSearch}
        onLogoClick={handleLogoClick}
        showSearch={true}
      />

      {/* Search Results Notification */}
      {searchResults && (
        <div className="fixed top-24 right-4 z-30 bg-blue-500 text-white px-6 py-3 rounded-lg shadow-lg animate-fade-in-down">
          {searchResults}
        </div>
      )}

      {/* Hero Section */}
      <section id="home" className="pt-20 pb-32 px-4">
        <div className="max-w-7xl mx-auto text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6 animate-slide-up">
            Responsive Navigation Bar
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
            A fully-featured, accessible navigation component with sticky scroll, 
            search functionality, and mobile responsiveness.
          </p>
          <div className="flex flex-wrap justify-center gap-4">
            <button className="px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg shadow-lg transition-all duration-200 hover:scale-105">
              Get Started
            </button>
            <button className="px-8 py-4 bg-white hover:bg-gray-50 text-gray-900 font-semibold rounded-lg shadow-lg border-2 border-gray-200 transition-all duration-200 hover:scale-105">
              Learn More
            </button>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section id="features" className="py-20 px-4 bg-white">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold text-center text-gray-900 mb-4">
            Navigation Features
          </h2>
          <p className="text-center text-gray-600 mb-12 max-w-2xl mx-auto">
            Everything you need for a modern, professional navigation experience
          </p>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {/* Feature 1 */}
            <div className="p-6 bg-gradient-to-br from-blue-50 to-purple-50 rounded-xl border border-blue-100 hover:shadow-xl transition-shadow duration-300">
              <div className="w-12 h-12 bg-blue-600 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-11a1 1 0 10-2 0v2H7a1 1 0 100 2h2v2a1 1 0 102 0v-2h2a1 1 0 100-2h-2V7z" clipRule="evenodd" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Sticky Scroll</h3>
              <p className="text-gray-600">
                Navbar stays visible while scrolling with smooth animations and backdrop blur effect.
              </p>
            </div>

            {/* Feature 2 */}
            <div className="p-6 bg-gradient-to-br from-green-50 to-teal-50 rounded-xl border border-green-100 hover:shadow-xl transition-shadow duration-300">
              <div className="w-12 h-12 bg-green-600 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Smart Search</h3>
              <p className="text-gray-600">
                Built-in search bar with keyboard shortcuts (⌘K) and autocomplete support.
              </p>
            </div>

            {/* Feature 3 */}
            <div className="p-6 bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl border border-purple-100 hover:shadow-xl transition-shadow duration-300">
              <div className="w-12 h-12 bg-purple-600 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">User Dropdown</h3>
              <p className="text-gray-600">
                Elegant user profile dropdown with avatar, settings, and logout functionality.
              </p>
            </div>

            {/* Feature 4 */}
            <div className="p-6 bg-gradient-to-br from-yellow-50 to-orange-50 rounded-xl border border-yellow-100 hover:shadow-xl transition-shadow duration-300">
              <div className="w-12 h-12 bg-yellow-600 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M3 5a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zM3 10a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zM3 15a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Mobile Menu</h3>
              <p className="text-gray-600">
                Fully responsive with smooth hamburger menu animation and mobile-optimized layout.
              </p>
            </div>

            {/* Feature 5 */}
            <div className="p-6 bg-gradient-to-br from-red-50 to-pink-50 rounded-xl border border-red-100 hover:shadow-xl transition-shadow duration-300">
              <div className="w-12 h-12 bg-red-600 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M12.316 3.051a1 1 0 01.633 1.265l-4 12a1 1 0 11-1.898-.632l4-12a1 1 0 011.265-.633zM5.707 6.293a1 1 0 010 1.414L3.414 10l2.293 2.293a1 1 0 11-1.414 1.414l-3-3a1 1 0 010-1.414l3-3a1 1 0 011.414 0zm8.586 0a1 1 0 011.414 0l3 3a1 1 0 010 1.414l-3 3a1 1 0 11-1.414-1.414L16.586 10l-2.293-2.293a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">TypeScript</h3>
              <p className="text-gray-600">
                Fully typed with comprehensive interfaces for type safety and IDE support.
              </p>
            </div>

            {/* Feature 6 */}
            <div className="p-6 bg-gradient-to-br from-indigo-50 to-blue-50 rounded-xl border border-indigo-100 hover:shadow-xl transition-shadow duration-300">
              <div className="w-12 h-12 bg-indigo-600 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M3 3a1 1 0 000 2v8a2 2 0 002 2h2.586l-1.293 1.293a1 1 0 101.414 1.414L10 15.414l2.293 2.293a1 1 0 001.414-1.414L12.414 15H15a2 2 0 002-2V5a1 1 0 100-2H3zm11.707 4.707a1 1 0 00-1.414-1.414L10 9.586 8.707 8.293a1 1 0 00-1.414 0l-2 2a1 1 0 101.414 1.414L8 10.414l1.293 1.293a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Accessible</h3>
              <p className="text-gray-600">
                WCAG 2.1 AA compliant with ARIA labels, keyboard navigation, and screen reader support.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Component Demo Section */}
      <section id="products" className="py-20 px-4">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold text-center text-gray-900 mb-4">
            Component Structure
          </h2>
          <p className="text-center text-gray-600 mb-12 max-w-2xl mx-auto">
            Clean, modular architecture with reusable components
          </p>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white p-8 rounded-xl shadow-lg border border-gray-200">
              <div className="text-3xl mb-4">📱</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Navbar.tsx</h3>
              <p className="text-gray-600 mb-4">
                Main navigation component with logo, menu items, search bar, and user dropdown.
              </p>
              <div className="text-sm text-gray-500">
                <code className="bg-gray-100 px-2 py-1 rounded">NavbarProps</code>
              </div>
            </div>

            <div className="bg-white p-8 rounded-xl shadow-lg border border-gray-200">
              <div className="text-3xl mb-4">🍔</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">MobileMenu.tsx</h3>
              <p className="text-gray-600 mb-4">
                Slide-in mobile navigation with overlay and smooth animations.
              </p>
              <div className="text-sm text-gray-500">
                <code className="bg-gray-100 px-2 py-1 rounded">MobileMenuProps</code>
              </div>
            </div>

            <div className="bg-white p-8 rounded-xl shadow-lg border border-gray-200">
              <div className="text-3xl mb-4">👤</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">UserDropdown.tsx</h3>
              <p className="text-gray-600 mb-4">
                User profile dropdown with avatar, menu items, and logout action.
              </p>
              <div className="text-sm text-gray-500">
                <code className="bg-gray-100 px-2 py-1 rounded">UserDropdownProps</code>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Scroll Demo Section */}
      <section id="pricing" className="py-20 px-4 bg-white">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">
            Try Scrolling Down
          </h2>
          <p className="text-xl text-gray-600 mb-8">
            Watch the navbar transform with sticky behavior, backdrop blur, and progress bar
          </p>
          <div className="flex items-center justify-center gap-2 text-gray-400">
            <svg className="w-6 h-6 animate-bounce" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7 7m0 0l-7-7m7 7V3" />
            </svg>
            <span>Scroll to see the effect</span>
          </div>
        </div>
      </section>

      {/* Code Example Section */}
      <section id="about" className="py-20 px-4">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-4xl font-bold text-center text-gray-900 mb-12">
            Easy to Use
          </h2>
          
          <div className="bg-gray-900 text-gray-100 p-8 rounded-xl shadow-2xl overflow-x-auto">
            <pre className="text-sm">
              <code>{`import { Navbar } from './components/layout';
import { mockMenuItems, mockUser } from './data/mockNavigation';

function App() {
  const handleSearch = (query: string) => {
    console.log('Search:', query);
  };

  return (
    <Navbar
      menuItems={mockMenuItems}
      user={mockUser}
      onSearch={handleSearch}
      showSearch={true}
    />
  );
}`}</code>
            </pre>
          </div>
        </div>
      </section>

      {/* Contact Section */}
      <section id="contact" className="py-20 px-4 bg-gradient-to-br from-blue-600 to-purple-600 text-white">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl font-bold mb-4">
            Ready to Get Started?
          </h2>
          <p className="text-xl mb-8 text-blue-100">
            Integrate this navigation component into your project today
          </p>
          <button className="px-8 py-4 bg-white text-blue-600 font-semibold rounded-lg shadow-lg hover:shadow-xl transition-all duration-200 hover:scale-105">
            Download Component
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-4 bg-gray-900 text-white">
        <div className="max-w-7xl mx-auto text-center">
          <p>Built with React, TypeScript, Vite, and Tailwind CSS</p>
          <p className="text-gray-400 text-sm mt-2">
            Scroll to top to see the navbar in action
          </p>
        </div>
      </footer>
    </div>
  );
};

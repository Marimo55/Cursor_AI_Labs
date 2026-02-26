import {
  BrowserRouter as Router,
  Route,
  Routes,
  Navigate,
} from "react-router-dom";
import { NavbarDemo } from "./pages/NavbarDemo";
import { ProductShowcase } from "./pages/ProductShowcase";
import { Dashboard } from "./pages/Dashboard";
import { AnalyticsDashboard } from "./pages/AnalyticsDashboard";
import { ProductSearch } from "./pages/ProductSearch";
import { RegistrationForm } from "./pages/RegistrationForm";
import { KanbanBoardPage } from "./pages/KanbanBoard";
import { SocialFeedPage } from "./pages/SocialFeedPage";

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/exercise1" element={<ProductShowcase />} />
        <Route path="/exercise2" element={<NavbarDemo />} />
        <Route path="/exercise3" element={<Dashboard />} />
        <Route path="/exercise4" element={<AnalyticsDashboard />} />
        <Route path="/exercise5" element={<ProductSearch />} />
        <Route path="/exercise6/*" element={<RegistrationForm />} />
        <Route path="/exercise7" element={<KanbanBoardPage />} />
        <Route path="/exercise8" element={<SocialFeedPage />} />
        <Route path="/" element={<Navigate to="/exercise1" replace />} />
      </Routes>
    </Router>
  );
}

export default App;

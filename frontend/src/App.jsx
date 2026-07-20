import { Routes, Route } from "react-router-dom";
import Header from "./components/layout/Header.jsx";
import UploadPage from "./pages/UploadPage.jsx";
import WorkspacePage from "./pages/WorkspacePage.jsx";

export default function App() {
  return (
    <div className="min-h-screen bg-ink-950 bg-grid-fade bg-fixed">
      <Header />
      <main className="mx-auto max-w-7xl px-4 pb-16 pt-6 sm:px-6 lg:px-8">
        <Routes>
          <Route path="/" element={<UploadPage />} />
          <Route path="/workspace/:videoId" element={<WorkspacePage />} />
        </Routes>
      </main>
    </div>
  );
}

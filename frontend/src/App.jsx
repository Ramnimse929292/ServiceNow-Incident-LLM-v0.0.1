import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import ErrorBoundary from './components/ErrorBoundary'
import Dashboard from './pages/Dashboard'
import IncidentAnalysis from './pages/IncidentAnalysis'
import UploadSOP from './pages/UploadSOP'
import AdvancedAnalytics from './pages/AdvancedAnalytics'
import ConversationalQuery from './pages/ConversationalQuery'
import AskAI from './pages/AskAI'

function App() {
  return (
    <ErrorBoundary>
      <Router>
        <Layout>
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/analytics" element={<AdvancedAnalytics />} />
            <Route path="/conversational" element={<ConversationalQuery />} />
            <Route path="/ask-ai" element={<AskAI />} />
            <Route path="/incident/:incidentId" element={<IncidentAnalysis />} />
            <Route path="/upload-sop" element={<UploadSOP />} />
          </Routes>
        </Layout>
      </Router>
    </ErrorBoundary>
  )
}

export default App

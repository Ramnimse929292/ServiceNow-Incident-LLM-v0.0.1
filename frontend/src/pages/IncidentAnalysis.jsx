import { useState, useEffect, useRef } from 'react'
import { useParams, Link } from 'react-router-dom'
import axios from 'axios'
import { ArrowLeft, Search, Send, Trash2, Loader2, AlertCircle, BookOpen, FileText, CheckCircle, UserPlus, AlertTriangle, FileEdit } from 'lucide-react'

const IncidentAnalysis = () => {
  const { incidentId } = useParams()
  const [incident, setIncident] = useState(null)
  const [relatedIncidents, setRelatedIncidents] = useState([])
  const [kbArticles, setKbArticles] = useState([])
  const [problemTasks, setProblemTasks] = useState([])
  const [chatHistory, setChatHistory] = useState([])
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(true)
  const [searching, setSearching] = useState(false)
  const [sending, setSending] = useState(false)
  const [showActionModal, setShowActionModal] = useState(false)
  const [actionType, setActionType] = useState('')
  const [actionData, setActionData] = useState({ notes: '', assignTo: '', priority: '', customGroup: '' })
  const [actionLoading, setActionLoading] = useState(false)
  const [assignmentGroups, setAssignmentGroups] = useState([])
  const [loadingGroups, setLoadingGroups] = useState(false)
  const [searchType, setSearchType] = useState('all') // 'all', 'incidents', 'kb', 'ptasks'
  const [searchResults, setSearchResults] = useState({
    incidents: [],
    kb: [],
    ptasks: [],
    searched: false
  })
  const chatEndRef = useRef(null)
  
  useEffect(() => {
    fetchIncidentDetails()
  }, [incidentId])
  
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatHistory])
  
  const fetchIncidentDetails = async () => {
    try {
      setLoading(true)
      const response = await axios.get(`/api/incidents/${incidentId}`)
      setIncident(response.data.incident)
    } catch (err) {
      console.error('Error fetching incident:', err)
    } finally {
      setLoading(false)
    }
  }
  
  const searchRelated = async (type = 'all') => {
    try {
      setSearching(true)
      setSearchType(type)
      
      const newResults = { incidents: [], kb: [], ptasks: [], searched: true }
      
      // Search each type individually to avoid Promise.all issues
      if (type === 'all' || type === 'incidents') {
        try {
          const incidentRes = await axios.get(`/api/incidents/${incidentId}/related`)
          newResults.incidents = incidentRes.data.related_incidents || []
        } catch (err) {
          console.error('Error fetching incidents:', err)
          newResults.incidents = []
        }
      }
      
      if (type === 'all' || type === 'kb') {
        try {
          console.log('Fetching KB articles for incident:', incidentId)
          const kbRes = await axios.get(`/api/incidents/${incidentId}/kb-articles`)
          console.log('KB Response status:', kbRes.status)
          console.log('KB Response data:', kbRes.data)
          
          if (kbRes.data && Array.isArray(kbRes.data.kb_articles)) {
            newResults.kb = kbRes.data.kb_articles
            console.log('Set KB articles:', newResults.kb.length, 'articles')
          } else {
            console.log('Invalid KB response format:', kbRes.data)
            newResults.kb = []
          }
        } catch (err) {
          console.error('Error fetching KB articles:', err)
          console.error('Error details:', err.response?.data)
          newResults.kb = []
        }
      }
      
      if (type === 'all' || type === 'ptasks') {
        try {
          const ptaskRes = await axios.get(`/api/incidents/${incidentId}/problem-tasks`)
          newResults.ptasks = ptaskRes.data.problem_tasks || []
        } catch (err) {
          console.error('Error fetching P-Tasks:', err)
          newResults.ptasks = []
        }
      }
      
      // Ensure all arrays are properly initialized
      const safeResults = {
        incidents: Array.isArray(newResults.incidents) ? newResults.incidents : [],
        kb: Array.isArray(newResults.kb) ? newResults.kb : [],
        ptasks: Array.isArray(newResults.ptasks) ? newResults.ptasks : [],
        searched: true
      }
      
      console.log('Final search results:', safeResults)
      setSearchResults(safeResults)
      
      // Update old state for backward compatibility
      setRelatedIncidents(newResults.incidents)
      setKbArticles(newResults.kb)
      setProblemTasks(newResults.ptasks)
      
    } catch (err) {
      console.error('Error in search function:', err)
      setSearchResults({ incidents: [], kb: [], ptasks: [], searched: true })
      setRelatedIncidents([])
      setKbArticles([])
      setProblemTasks([])
    } finally {
      setSearching(false)
    }
  }
  
  const sendMessage = async (e) => {
    e.preventDefault()
    if (!message.trim() || sending) return
    
    const userMessage = message
    setMessage('')
    setChatHistory(prev => [...prev, { role: 'user', content: userMessage }])
    
    try {
      setSending(true)
      // Get LLM model from localStorage or use default
      const llmModel = localStorage.getItem('llmModel') || 'llama3.2:1b'
      const response = await axios.post('/api/chat', {
        message: userMessage,
        incident: incident,
        model: llmModel
      })
      setChatHistory(prev => [...prev, { role: 'assistant', content: response.data.response }])
    } catch (err) {
      console.error('Error sending message:', err)
      setChatHistory(prev => [...prev, { 
        role: 'assistant', 
        content: 'Sorry, I encountered an error. Please try again.' 
      }])
    } finally {
      setSending(false)
    }
  }
  
  const clearChat = () => {
    setChatHistory([])
  }
  
  const openActionModal = async (type) => {
    setActionType(type)
    setShowActionModal(true)
    
    // Extract priority number from formats like "3 - Medium" or "3"
    const priorityNumber = incident.priority ? incident.priority.toString().split(' ')[0] : '3'
    
    setActionData({ notes: '', assignTo: '', priority: priorityNumber, customGroup: '' })
    
    // Fetch assignment groups if assigning
    if (type === 'assign') {
      await fetchAssignmentGroups()
    }
  }
  
  const fetchAssignmentGroups = async () => {
    try {
      setLoadingGroups(true)
      const response = await axios.get('/api/assignment-groups')
      setAssignmentGroups(response.data.assignment_groups || [])
    } catch (err) {
      console.error('Error fetching assignment groups:', err)
      // Set default groups if API fails
      setAssignmentGroups([
        {name: 'Network Team', sys_id: 'network'},
        {name: 'Application Team', sys_id: 'app'},
        {name: 'Database Team', sys_id: 'db'},
        {name: 'Security Team', sys_id: 'security'},
        {name: 'Infrastructure Team', sys_id: 'infra'}
      ])
    } finally {
      setLoadingGroups(false)
    }
  }
  
  const handleAction = async () => {
    try {
      setActionLoading(true)
      let response
      let message = ''
      
      switch(actionType) {
        case 'resolve':
          response = await axios.post(`/api/incidents/${incident.number}/resolve`, {
            notes: actionData.notes
          })
          message = response.data.message || `Incident ${incident.number} resolved successfully`
          break
        case 'assign':
          const groupToAssign = actionData.assignTo === 'custom' ? actionData.customGroup : actionData.assignTo
          response = await axios.post(`/api/incidents/${incident.number}/assign`, {
            assignment_group: groupToAssign
          })
          message = response.data.message || `Incident ${incident.number} assigned to ${groupToAssign}`
          break
        case 'priority':
          console.log('Changing priority to:', actionData.priority)
          response = await axios.post(`/api/incidents/${incident.number}/priority`, {
            priority: actionData.priority
          })
          console.log('Priority response:', response.data)
          message = response.data.message || `Incident ${incident.number} priority changed to P${actionData.priority}`
          break
        case 'notes':
          response = await axios.post(`/api/incidents/${incident.number}/notes`, {
            notes: actionData.notes
          })
          message = response.data.message || `Notes added to incident ${incident.number}`
          break
      }
      
      // Add success message to chat history
      const successMessage = response.data.simulated 
        ? `⚠️ ${message}\n\n${response.data.note}\n\n💡 The action was simulated because your ServiceNow user has read-only access. To enable real updates, ask your ServiceNow administrator to grant you the 'itil' or 'incident_manager' role.`
        : `✅ Success! ${message}\n\nThe incident has been updated in ServiceNow.`
      
      setChatHistory(prev => [...prev, { 
        role: 'assistant', 
        content: successMessage
      }])
      
      setShowActionModal(false)
      setActionData({ notes: '', assignTo: '', priority: '', customGroup: '' })
      
      // Refresh incident details
      setTimeout(() => fetchIncidentDetails(), 1000)
    } catch (err) {
      console.error('Error performing action:', err)
      setChatHistory(prev => [...prev, { 
        role: 'assistant', 
        content: `❌ Error: ${err.response?.data?.error || err.message || 'Failed to perform action'}\n\nPlease try again or check your ServiceNow connection.` 
      }])
    } finally {
      setActionLoading(false)
    }
  }
  
  const getPriorityClass = (priority) => {
    const p = priority.toString().split(' ')[0] || priority
    const classes = {
      '1': 'bg-red-500/20 text-red-400 border-red-500',
      '2': 'bg-orange-500/20 text-orange-400 border-orange-500',
      '3': 'bg-blue-500/20 text-blue-400 border-blue-500',
      '4': 'bg-green-500/20 text-green-400 border-green-500',
    }
    return classes[p] || 'bg-gray-500/20 text-gray-400 border-gray-500'
  }
  
  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <Loader2 className="w-12 h-12 animate-spin text-primary-500" />
      </div>
    )
  }
  
  if (!incident) {
    return (
      <div className="card bg-red-500/10 border-red-500">
        <div className="flex items-center space-x-3">
          <AlertCircle className="w-6 h-6 text-red-500" />
          <p className="text-red-400">Incident not found</p>
        </div>
      </div>
    )
  }
  
  return (
    <div className="space-y-6">
      {/* Back Button */}
      <Link to="/dashboard" className="inline-flex items-center space-x-2 text-primary-400 hover:text-primary-300">
        <ArrowLeft className="w-5 h-5" />
        <span>Back to Dashboard</span>
      </Link>
      
      {/* Incident Details */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          {/* Header */}
          <div className="card">
            <div className="flex items-start justify-between mb-4">
              <div className="flex-1">
                <h1 className="text-3xl font-bold text-primary-400 mb-2">{incident.number}</h1>
                <h2 className="text-xl text-gray-300">{incident.short_description}</h2>
              </div>
              <span className={`px-4 py-2 rounded-full text-lg font-semibold border ${getPriorityClass(incident.priority)}`}>
                P{incident.priority.toString().split(' ')[0]}
              </span>
            </div>
            
            {/* Description */}
            <div className="mt-6">
              <h3 className="text-lg font-semibold mb-2">Description</h3>
              {incident.description ? (
                <p className="text-gray-300 bg-gray-800/50 p-4 rounded-lg">{incident.description}</p>
              ) : (
                <p className="text-gray-500 italic">No detailed description available</p>
              )}
            </div>
            
            {/* Status Info */}
            <div className="grid grid-cols-3 gap-4 mt-6">
              <div className="bg-green-500/10 border border-green-500 rounded-lg p-4">
                <p className="text-sm text-gray-400 mb-1">State</p>
                <p className="font-semibold text-green-400">{incident.state}</p>
              </div>
              <div className="bg-blue-500/10 border border-blue-500 rounded-lg p-4">
                <p className="text-sm text-gray-400 mb-1">Category</p>
                <p className="font-semibold text-blue-400">{incident.category}</p>
              </div>
              <div className="bg-orange-500/10 border border-orange-500 rounded-lg p-4">
                <p className="text-sm text-gray-400 mb-1">Created</p>
                <p className="font-semibold text-orange-400">{incident.sys_created_on.split(' ')[0]}</p>
              </div>
            </div>
          </div>
          
          {/* Search Related */}
          <div className="card">
            {/* Search Options */}
            <div className="mb-6">
              <div className="flex flex-wrap gap-2 mb-4">
                <button
                  onClick={() => searchRelated('all')}
                  disabled={searching}
                  className="btn-primary flex items-center"
                >
                  {searching && searchType === 'all' ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin mr-2" />
                      Searching All...
                    </>
                  ) : (
                    <>
                      <Search className="w-4 h-4 mr-2" />
                      Search All (Incidents, KB & P-Tasks)
                    </>
                  )}
                </button>
              </div>
              
              <div className="flex flex-wrap gap-2">
                <button
                  onClick={() => searchRelated('incidents')}
                  disabled={searching}
                  className="btn-secondary flex items-center text-sm"
                >
                  {searching && searchType === 'incidents' ? (
                    <Loader2 className="w-4 h-4 animate-spin mr-1" />
                  ) : (
                    <Search className="w-4 h-4 mr-1" />
                  )}
                  Related Incidents
                </button>
                
                <button
                  onClick={() => searchRelated('kb')}
                  disabled={searching}
                  className="btn-secondary flex items-center text-sm"
                >
                  {searching && searchType === 'kb' ? (
                    <Loader2 className="w-4 h-4 animate-spin mr-1" />
                  ) : (
                    <Search className="w-4 h-4 mr-1" />
                  )}
                  KB Articles
                </button>
                
                <button
                  onClick={() => searchRelated('ptasks')}
                  disabled={searching}
                  className="btn-secondary flex items-center text-sm"
                >
                  {searching && searchType === 'ptasks' ? (
                    <Loader2 className="w-4 h-4 animate-spin mr-1" />
                  ) : (
                    <Search className="w-4 h-4 mr-1" />
                  )}
                  Problem Tasks
                </button>
              </div>
            </div>
            
            {/* Related Incidents */}
            {searchResults.searched && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-3 text-green-400">🔗 Related Incidents</h3>
                {searchResults.incidents.length > 0 ? (
                  <div className="space-y-2">
                    {searchResults.incidents.map((related, idx) => (
                      <div key={idx} className="bg-gray-800 p-3 rounded-lg border border-gray-700">
                        <div className="flex justify-between items-start">
                          <div>
                            <span className="font-medium text-green-400">{related.number}</span>
                            <p className="text-sm text-gray-300 mt-1">{related.short_description}</p>
                            <p className="text-xs text-gray-500 mt-1">Priority: {related.priority} | State: {related.state}</p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="bg-gray-800 p-4 rounded-lg border border-gray-700 text-center">
                    <p className="text-gray-400">❌ No related incidents found</p>
                    <p className="text-xs text-gray-500 mt-1">Try searching with different keywords or check similar incidents manually</p>
                  </div>
                )}
              </div>
            )}
            
            {/* KB Articles */}
            {searchResults.searched && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-3 text-orange-400">📚 KB Articles</h3>
                {searchResults.kb && searchResults.kb.length > 0 ? (
                  <div className="space-y-2">
                    {searchResults.kb.map((kb, idx) => (
                      <div key={idx} className="bg-gray-800 p-3 rounded-lg border border-gray-700">
                        <div className="flex justify-between items-start">
                          <div className="flex-1">
                            <span className="font-medium text-orange-400">{kb.number}</span>
                            <p className="text-sm text-gray-300 mt-1">{kb.short_description}</p>
                            <p className="text-xs text-gray-500 mt-1">Category: {kb.kb_category}</p>
                          </div>
                          {kb.link && (
                            <a
                              href={kb.link}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="btn-secondary text-xs ml-2"
                            >
                              View
                            </a>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="bg-gray-800 p-4 rounded-lg border border-gray-700 text-center">
                    <p className="text-gray-400">❌ No KB articles found</p>
                    <p className="text-xs text-gray-500 mt-1">Try searching with different keywords or check similar KB articles manually</p>
                  </div>
                )}
              </div>
            )}
            
            {/* Problem Tasks */}
            {searchResults.searched && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-3 text-purple-400">🚨 Problem Tasks</h3>
                {searchResults.ptasks.length > 0 ? (
                  <div className="space-y-2">
                    {searchResults.ptasks.map((task, idx) => (
                      <div key={idx} className="bg-gray-800 p-3 rounded-lg border border-gray-700">
                        <div className="flex justify-between items-start">
                          <div>
                            <span className="font-medium text-purple-400">{task.number}</span>
                            <p className="text-sm text-gray-300 mt-1">{task.short_description}</p>
                            <p className="text-xs text-gray-500 mt-1">Priority: {task.priority} | State: {task.state}</p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="bg-gray-800 p-4 rounded-lg border border-gray-700 text-center">
                    <p className="text-gray-400">❌ No problem tasks found</p>
                    <p className="text-xs text-gray-500 mt-1">Try searching with different keywords or check similar problem tasks manually</p>
                  </div>
                )}
              </div>
            )}
            
            {/* No Results Message - Only show if not searched yet */}
            {!searchResults.searched && (
              <div className="text-center py-8 text-gray-400">
                <Search className="w-12 h-12 mx-auto mb-4 opacity-50" />
                <p>Ready to search for related content.</p>
                <p className="text-sm mt-2">Use the buttons above to find related incidents, KB articles, and problem tasks.</p>
              </div>
            )}
          </div>
        </div>
        
        {/* Sidebar */}
        <div className="space-y-6">
          {/* Quick Actions */}
          <div className="card">
            <h3 className="text-lg font-semibold mb-4">Quick Actions</h3>
            <div className="space-y-2">
              <button
                onClick={() => openActionModal('resolve')}
                className="w-full btn-primary flex items-center justify-center space-x-2 bg-green-600 hover:bg-green-700"
              >
                <CheckCircle className="w-4 h-4" />
                <span>Resolve Incident</span>
              </button>
              <button
                onClick={() => openActionModal('assign')}
                className="w-full btn-secondary flex items-center justify-center space-x-2"
              >
                <UserPlus className="w-4 h-4" />
                <span>Assign to Team</span>
              </button>
              <button
                onClick={() => openActionModal('priority')}
                className="w-full btn-secondary flex items-center justify-center space-x-2"
              >
                <AlertTriangle className="w-4 h-4" />
                <span>Change Priority</span>
              </button>
              <button
                onClick={() => openActionModal('notes')}
                className="w-full btn-secondary flex items-center justify-center space-x-2"
              >
                <FileEdit className="w-4 h-4" />
                <span>Add Notes</span>
              </button>
            </div>
          </div>
          
          <div className="card">
            <h3 className="text-lg font-semibold mb-4">Quick Stats</h3>
            <div className="space-y-3">
              <div>
                <p className="text-sm text-gray-400">Assigned To</p>
                <p className="font-semibold">{incident.assigned_to}</p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Assignment Group</p>
                <p className="font-semibold">{incident.assignment_group}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      {/* AI Chat */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-semibold flex items-center space-x-2">
            <span>💬</span>
            <span>AI Assistant Chat</span>
          </h3>
          {chatHistory.length > 0 && (
            <button onClick={clearChat} className="btn-secondary flex items-center space-x-2">
              <Trash2 className="w-4 h-4" />
              <span>Clear</span>
            </button>
          )}
        </div>
        
        {/* Chat Messages */}
        <div className="bg-gray-800/50 rounded-lg p-4 h-96 overflow-y-auto mb-4">
          {chatHistory.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="text-6xl mb-4">🤖</div>
              <h4 className="text-xl font-semibold text-primary-400 mb-2">AI Assistant Ready</h4>
              <p className="text-gray-400 mb-4">I'm here to help you with incident analysis and resolution.</p>
              <div className="bg-gray-700/50 rounded-lg p-4 text-left max-w-md">
                <p className="text-primary-400 font-semibold mb-2">💡 Try asking:</p>
                <ul className="space-y-1 text-sm text-gray-300">
                  <li>• "Hi" or "Hello"</li>
                  <li>• "How do I resolve this incident?"</li>
                  <li>• "What are the next steps?"</li>
                  <li>• "What could be causing this issue?"</li>
                </ul>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              {chatHistory.map((msg, idx) => (
                <div
                  key={idx}
                  className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[70%] rounded-2xl p-4 ${
                      msg.role === 'user'
                        ? 'gradient-bg text-white rounded-br-sm'
                        : 'bg-gray-700 text-gray-100 rounded-bl-sm border border-primary-500/20'
                    }`}
                  >
                    <p className="font-semibold mb-1 text-sm">
                      {msg.role === 'user' ? 'You' : '🤖 AI Assistant'}
                    </p>
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                  </div>
                </div>
              ))}
              <div ref={chatEndRef} />
            </div>
          )}
        </div>
        
        {/* Chat Input */}
        <form onSubmit={sendMessage} className="flex space-x-2">
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Ask me anything about this incident..."
            className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 focus:outline-none focus:border-primary-500"
            disabled={sending}
          />
          <button
            type="submit"
            disabled={sending || !message.trim()}
            className="btn-primary flex items-center space-x-2"
          >
            {sending ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </button>
        </form>
      </div>
      
      {/* Action Modal */}
      {showActionModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={() => setShowActionModal(false)}>
          <div className="bg-gray-800 rounded-lg p-6 max-w-md w-full mx-4 border border-gray-700" onClick={(e) => e.stopPropagation()}>
            <h3 className="text-xl font-bold mb-4">
              {actionType === 'resolve' && '✅ Resolve Incident'}
              {actionType === 'assign' && '👥 Assign to Team'}
              {actionType === 'priority' && '⚠️ Change Priority'}
              {actionType === 'notes' && '📝 Add Notes'}
            </h3>
            
            <div className="space-y-4">
              {actionType === 'resolve' && (
                <div>
                  <label className="block text-sm font-semibold mb-2">Resolution Notes</label>
                  <textarea
                    value={actionData.notes}
                    onChange={(e) => setActionData({...actionData, notes: e.target.value})}
                    placeholder="Enter resolution notes..."
                    className="w-full bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 h-32 focus:outline-none focus:border-primary-500"
                  />
                </div>
              )}
              
              {actionType === 'assign' && (
                <div>
                  <label className="block text-sm font-semibold mb-2">Assign To</label>
                  {loadingGroups ? (
                    <div className="flex items-center justify-center py-4">
                      <Loader2 className="w-5 h-5 animate-spin" />
                      <span className="ml-2">Loading groups...</span>
                    </div>
                  ) : (
                    <>
                      <select
                        value={actionData.assignTo}
                        onChange={(e) => setActionData({...actionData, assignTo: e.target.value, customGroup: ''})}
                        className="w-full bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 focus:outline-none focus:border-primary-500"
                      >
                        <option value="">Select team...</option>
                        {assignmentGroups.map((group, idx) => (
                          <option key={idx} value={group.name}>
                            {group.name} {group.description && `- ${group.description}`}
                          </option>
                        ))}
                        <option value="custom">Custom Group...</option>
                      </select>
                      {actionData.assignTo === 'custom' && (
                        <input
                          type="text"
                          value={actionData.customGroup}
                          onChange={(e) => setActionData({...actionData, customGroup: e.target.value})}
                          placeholder="Enter custom assignment group"
                          className="w-full mt-2 bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 focus:outline-none focus:border-primary-500"
                        />
                      )}
                    </>
                  )}
                </div>
              )}
              
              {actionType === 'priority' && (
                <div>
                  <label className="block text-sm font-semibold mb-2">New Priority</label>
                  <select
                    value={actionData.priority}
                    onChange={(e) => setActionData({...actionData, priority: e.target.value})}
                    className="w-full bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 focus:outline-none focus:border-primary-500"
                  >
                    <option value="1">P1 - Critical</option>
                    <option value="2">P2 - High</option>
                    <option value="3">P3 - Medium</option>
                    <option value="4">P4 - Low</option>
                  </select>
                </div>
              )}
              
              {actionType === 'notes' && (
                <div>
                  <label className="block text-sm font-semibold mb-2">Notes</label>
                  <textarea
                    value={actionData.notes}
                    onChange={(e) => setActionData({...actionData, notes: e.target.value})}
                    placeholder="Enter your notes..."
                    className="w-full bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 h-32 focus:outline-none focus:border-primary-500"
                  />
                </div>
              )}
            </div>
            
            <div className="flex space-x-3 mt-6">
              <button
                onClick={() => setShowActionModal(false)}
                className="flex-1 btn-secondary"
                disabled={actionLoading}
              >
                Cancel
              </button>
              <button
                onClick={handleAction}
                className="flex-1 btn-primary"
                disabled={actionLoading || 
                  (actionType === 'assign' && (!actionData.assignTo || (actionData.assignTo === 'custom' && !actionData.customGroup))) || 
                  ((actionType === 'resolve' || actionType === 'notes') && !actionData.notes)}
              >
                {actionLoading ? 'Processing...' : 'Confirm'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default IncidentAnalysis

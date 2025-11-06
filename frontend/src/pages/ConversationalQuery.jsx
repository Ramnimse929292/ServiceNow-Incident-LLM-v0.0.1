import { useState } from 'react'
import axios from 'axios'
import { Send, Loader2, Sparkles } from 'lucide-react'

const ConversationalQuery = () => {
  const [query, setQuery] = useState('')
  const [response, setResponse] = useState('')
  const [loading, setLoading] = useState(false)
  const [history, setHistory] = useState([])
  
  const exampleQueries = [
    "Show me all P1 incidents",
    "What happened this week?",
    "Show open incidents",
    "Give me a summary",
    "Show high priority incidents",
    "What are the trends?",
  ]
  
  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!query.trim() || loading) return
    
    const userQuery = query
    setQuery('')
    setHistory(prev => [...prev, { type: 'user', content: userQuery }])
    
    try {
      setLoading(true)
      // Get LLM model from localStorage or use default
      const llmModel = localStorage.getItem('llmModel') || 'llama3.2:1b'
      const res = await axios.post('/api/chat/conversational', { 
        query: userQuery,
        model: llmModel
      })
      setResponse(res.data.response)
      setHistory(prev => [...prev, { type: 'assistant', content: res.data.response }])
    } catch (err) {
      const errorMsg = 'Sorry, I encountered an error. Please try again.'
      setResponse(errorMsg)
      setHistory(prev => [...prev, { type: 'assistant', content: errorMsg }])
    } finally {
      setLoading(false)
    }
  }
  
  const handleExampleClick = (example) => {
    setQuery(example)
  }
  
  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div className="gradient-bg rounded-2xl p-8 text-center shadow-2xl">
        <div className="flex items-center justify-center space-x-3 mb-2">
          <Sparkles className="w-10 h-10" />
          <h1 className="text-4xl font-bold">Ask AI Anything</h1>
        </div>
        <p className="text-lg opacity-90">Conversational incident queries powered by AI</p>
      </div>
      
      {/* Chat History */}
      <div className="card min-h-[400px] max-h-[600px] overflow-y-auto">
        {history.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center py-12">
            <Sparkles className="w-20 h-20 text-primary-500 mb-4" />
            <h2 className="text-2xl font-bold mb-2">Start a Conversation</h2>
            <p className="text-gray-400 mb-6">Ask me anything about your incidents</p>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-2xl">
              {exampleQueries.map((example, idx) => (
                <button
                  key={idx}
                  onClick={() => handleExampleClick(example)}
                  className="bg-gray-800 hover:bg-gray-700 text-left px-4 py-3 rounded-lg transition-all border border-gray-700 hover:border-primary-500"
                >
                  💬 {example}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            {history.map((msg, idx) => (
              <div
                key={idx}
                className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[80%] rounded-2xl p-4 ${
                    msg.type === 'user'
                      ? 'gradient-bg text-white rounded-br-sm'
                      : 'bg-gray-800 text-gray-100 rounded-bl-sm border border-primary-500/20'
                  }`}
                >
                  <p className="font-semibold mb-1 text-sm">
                    {msg.type === 'user' ? 'You' : '🤖 AI Assistant'}
                  </p>
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex justify-start">
                <div className="bg-gray-800 rounded-2xl p-4 border border-primary-500/20">
                  <Loader2 className="w-6 h-6 animate-spin text-primary-500" />
                </div>
              </div>
            )}
          </div>
        )}
      </div>
      
      {/* Input */}
      <form onSubmit={handleSubmit} className="card">
        <div className="flex space-x-3">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask me anything... (e.g., 'Show me all P1 incidents this week')"
            className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 focus:outline-none focus:border-primary-500 text-lg"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="btn-primary flex items-center space-x-2 px-6"
          >
            {loading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </button>
        </div>
        
        {/* Quick Actions */}
        <div className="mt-4 flex flex-wrap gap-2">
          <span className="text-sm text-gray-400">Quick queries:</span>
          {exampleQueries.slice(0, 3).map((example, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => handleExampleClick(example)}
              className="text-sm bg-gray-800 hover:bg-gray-700 px-3 py-1 rounded-full transition-all"
            >
              {example}
            </button>
          ))}
        </div>
      </form>
      
      {/* Info */}
      <div className="card bg-blue-500/10 border-blue-500">
        <h3 className="font-semibold text-blue-400 mb-2">💡 What can I help you with?</h3>
        <ul className="space-y-1 text-sm text-gray-300">
          <li>• Query incidents by priority, state, or time period</li>
          <li>• Get summaries and overviews</li>
          <li>• Analyze trends and patterns</li>
          <li>• Find specific incidents or categories</li>
          <li>• Ask natural language questions about your data</li>
        </ul>
      </div>
    </div>
  )
}

export default ConversationalQuery

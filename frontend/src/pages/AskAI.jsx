import { useState } from 'react'
import axios from 'axios'
import { Send, Bot, User, FileText, AlertCircle, Loader2 } from 'lucide-react'

const AskAI = () => {
  const [query, setQuery] = useState('')
  const [searchType, setSearchType] = useState('both') // 'incidents', 'sop', 'both'
  const [chatHistory, setChatHistory] = useState([])
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!query.trim() || loading) return

    const userMessage = { type: 'user', content: query }
    setChatHistory(prev => [...prev, userMessage])
    setLoading(true)

    try {
      let response
      
      if (searchType === 'incidents') {
        // Search incidents only
        response = await axios.post('/api/conversational-query', {
          query: query,
          context_type: 'incidents'
        })
      } else if (searchType === 'sop') {
        // Search SOPs only
        response = await axios.post('/api/ask-sop', {
          question: query
        })
      } else {
        // Search both incidents and SOPs
        response = await axios.post('/api/ask-ai-combined', {
          question: query
        })
      }

      const aiMessage = { 
        type: 'ai', 
        content: response.data.response || response.data.answer,
        searchType: searchType
      }
      setChatHistory(prev => [...prev, aiMessage])
      
    } catch (err) {
      console.error('Error asking AI:', err)
      const errorMessage = { 
        type: 'ai', 
        content: 'Sorry, I encountered an error. Please try again.',
        error: true
      }
      setChatHistory(prev => [...prev, errorMessage])
    } finally {
      setLoading(false)
      setQuery('')
    }
  }

  const clearChat = () => {
    setChatHistory([])
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="gradient-bg rounded-2xl p-8 text-center shadow-2xl">
        <h1 className="text-4xl font-bold mb-2">Ask AI Assistant</h1>
        <p className="text-lg opacity-90">Get answers from incidents and SOPs</p>
      </div>

      {/* Search Type Selector */}
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Search In:</h3>
        <div className="flex space-x-4">
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="radio"
              value="both"
              checked={searchType === 'both'}
              onChange={(e) => setSearchType(e.target.value)}
              className="text-primary-500"
            />
            <span>Both Incidents & SOPs</span>
          </label>
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="radio"
              value="incidents"
              checked={searchType === 'incidents'}
              onChange={(e) => setSearchType(e.target.value)}
              className="text-primary-500"
            />
            <span>Incidents Only</span>
          </label>
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="radio"
              value="sop"
              checked={searchType === 'sop'}
              onChange={(e) => setSearchType(e.target.value)}
              className="text-primary-500"
            />
            <span>SOPs Only</span>
          </label>
        </div>
      </div>

      {/* Chat Interface */}
      <div className="card">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-2xl font-bold">AI Chat</h2>
          {chatHistory.length > 0 && (
            <button onClick={clearChat} className="btn-secondary text-sm">
              Clear Chat
            </button>
          )}
        </div>

        {/* Chat History */}
        <div className="space-y-4 mb-6 max-h-96 overflow-y-auto">
          {chatHistory.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <Bot className="w-16 h-16 mx-auto mb-4 opacity-50" />
              <p>Ask me anything about incidents or SOPs!</p>
              <p className="text-sm mt-2">
                Examples: "How to troubleshoot network issues?", "Show me recent P1 incidents", "What's the SOP for password reset?"
              </p>
            </div>
          ) : (
            chatHistory.map((message, idx) => (
              <div key={idx} className={`flex items-start space-x-3 ${
                message.type === 'user' ? 'justify-end' : 'justify-start'
              }`}>
                {message.type === 'ai' && (
                  <div className="flex-shrink-0">
                    <Bot className="w-8 h-8 text-primary-400" />
                  </div>
                )}
                
                <div className={`max-w-3xl rounded-lg p-4 ${
                  message.type === 'user' 
                    ? 'bg-primary-600 text-white' 
                    : message.error
                    ? 'bg-red-500/10 border border-red-500'
                    : 'bg-gray-800 border border-gray-700'
                }`}>
                  <div className="flex items-center space-x-2 mb-2">
                    {message.type === 'user' ? (
                      <User className="w-4 h-4" />
                    ) : message.error ? (
                      <AlertCircle className="w-4 h-4 text-red-400" />
                    ) : (
                      <FileText className="w-4 h-4 text-primary-400" />
                    )}
                    <span className="text-sm font-medium">
                      {message.type === 'user' ? 'You' : 'AI Assistant'}
                      {message.searchType && ` (${message.searchType})`}
                    </span>
                  </div>
                  <p className="whitespace-pre-wrap">{message.content}</p>
                </div>

                {message.type === 'user' && (
                  <div className="flex-shrink-0">
                    <User className="w-8 h-8 text-primary-400" />
                  </div>
                )}
              </div>
            ))
          )}
          
          {loading && (
            <div className="flex items-start space-x-3">
              <Bot className="w-8 h-8 text-primary-400" />
              <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
                <div className="flex items-center space-x-2">
                  <Loader2 className="w-4 h-4 animate-spin text-primary-400" />
                  <span className="text-sm">AI is thinking...</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Input Form */}
        <form onSubmit={handleSubmit} className="flex space-x-3">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={`Ask about ${searchType === 'both' ? 'incidents and SOPs' : searchType}...`}
            className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 focus:outline-none focus:border-primary-500"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={!query.trim() || loading}
            className="btn-primary flex items-center space-x-2 px-6"
          >
            {loading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
            <span>Ask</span>
          </button>
        </form>
      </div>

      {/* Tips */}
      <div className="card bg-blue-500/10 border-blue-500">
        <div className="flex items-start space-x-3">
          <AlertCircle className="w-6 h-6 text-blue-400 flex-shrink-0 mt-1" />
          <div>
            <h3 className="font-semibold text-blue-400 mb-1">Tips for Better Results</h3>
            <ul className="text-gray-300 text-sm space-y-1">
              <li>• Be specific in your questions</li>
              <li>• Use keywords related to your problem</li>
              <li>• Ask about procedures, troubleshooting steps, or incident patterns</li>
              <li>• Choose the right search type for your query</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}

export default AskAI

import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { 
  AlertCircle, Users, FolderOpen, Loader2, Settings, RefreshCw, 
  Filter, Search, TrendingUp, Clock, Target, CheckCircle2,
  Calendar, BarChart3, Eye, ArrowRight, Zap, Shield, Activity
} from 'lucide-react'

const Dashboard = () => {
  const [incidents, setIncidents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [groupedIncidents, setGroupedIncidents] = useState({})
  const [incidentCount, setIncidentCount] = useState(50)
  const [customCount, setCustomCount] = useState('')
  const [llmModel, setLlmModel] = useState('llama3.2:1b')
  const [customModel, setCustomModel] = useState('')
  const [showSettings, setShowSettings] = useState(false)
  const [selectedGroup, setSelectedGroup] = useState('all')
  const [searchTerm, setSearchTerm] = useState('')
  const [priorityFilter, setPriorityFilter] = useState('all')
  const [stateFilter, setStateFilter] = useState('all')
  const [assignmentGroups, setAssignmentGroups] = useState([])
  const [viewMode, setViewMode] = useState('teams') // 'teams', 'cards' or 'table'
  const [selectedTeamIncidents, setSelectedTeamIncidents] = useState([])
  const [showTeamDetails, setShowTeamDetails] = useState(false)
  const [selectedTeamName, setSelectedTeamName] = useState('')
  const navigate = useNavigate()
  
  // Helper function to safely extract values from ServiceNow objects
  const safeGetValue = (field) => {
    if (!field) return ''
    if (field === null || field === undefined) return ''
    if (typeof field === 'string') return field
    if (typeof field === 'number') return field.toString()
    if (typeof field === 'boolean') return field.toString()
    if (typeof field === 'object') {
      if (field.display_value !== undefined) return field.display_value || ''
      if (field.value !== undefined) return field.value || ''
      if (field.link !== undefined) return field.link || ''
      // If it's an object but doesn't have expected properties, convert to string
      try {
        return JSON.stringify(field)
      } catch (e) {
        return '[Object]'
      }
    }
    try {
      return field.toString()
    } catch (e) {
      return '[Invalid Value]'
    }
  }
  
  useEffect(() => {
    fetchIncidents()
  }, [incidentCount])
  
  const fetchIncidents = async () => {
    try {
      setLoading(true)
      
      // Fetch incidents first, assignment groups separately with fallback
      const incidentsRes = await axios.get(`/api/incidents?limit=${incidentCount}`)
      let assignmentGroupsData = []
      
      try {
        const groupsRes = await axios.get('/api/assignment-groups')
        assignmentGroupsData = groupsRes.data.assignment_groups || []
      } catch (groupError) {
        console.warn('Failed to fetch assignment groups:', groupError)
        assignmentGroupsData = []
      }
      
      setIncidents(incidentsRes.data.incidents)
      setAssignmentGroups(assignmentGroupsData)
      
      // Group incidents by assignment group
      const grouped = incidentsRes.data.incidents.reduce((acc, incident) => {
        const group = safeGetValue(incident.assignment_group) || 'Unassigned'
        if (!acc[group]) {
          acc[group] = []
        }
        acc[group].push(incident)
        return acc
      }, {})
      
      setGroupedIncidents(grouped)
      setError(null)
    } catch (err) {
      setError('Failed to fetch incidents. Please check your backend connection.')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const getPriorityClass = (priority) => {
    const p = safeGetValue(priority).toString().split(' ')[0] || priority
    const classes = {
      '1': 'bg-red-500/20 text-red-400 border-red-500',
      '2': 'bg-orange-500/20 text-orange-400 border-orange-500',
      '3': 'bg-blue-500/20 text-blue-400 border-blue-500',
      '4': 'bg-green-500/20 text-green-400 border-green-500',
    }
    return classes[p] || 'bg-gray-500/20 text-gray-400 border-gray-500'
  }
  
  const getStateClass = (state) => {
    const stateValue = safeGetValue(state)
    const stateMap = {
      'New': 'bg-blue-500',
      'In Progress': 'bg-orange-500',
      'Resolved': 'bg-green-500',
      'Closed': 'bg-purple-500',
    }
    return stateMap[stateValue] || 'bg-gray-500'
  }
  
  // Filter incidents based on selected filters
  const filteredIncidents = incidents.filter(incident => {
    if (!incident) return false
    
    const assignmentGroup = safeGetValue(incident.assignment_group) || 'Unassigned'
    const shortDescription = safeGetValue(incident.short_description)
    const number = safeGetValue(incident.number)
    const category = safeGetValue(incident.category)
    const priority = safeGetValue(incident.priority)
    const state = safeGetValue(incident.state)
    
    const matchesGroup = selectedGroup === 'all' || assignmentGroup === selectedGroup
    const matchesSearch = searchTerm === '' || 
      shortDescription.toLowerCase().includes(searchTerm.toLowerCase()) ||
      number.toLowerCase().includes(searchTerm.toLowerCase()) ||
      category.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesPriority = priorityFilter === 'all' || priority.toString().split(' ')[0] === priorityFilter
    const matchesState = stateFilter === 'all' || state === stateFilter
    
    return matchesGroup && matchesSearch && matchesPriority && matchesState
  })

  const stats = {
    total: incidents.length,
    filtered: filteredIncidents.length,
    highPriority: incidents.filter(i => {
      if (!i) return false
      const priority = safeGetValue(i.priority)
      return ['1', '2'].includes(priority.toString().split(' ')[0])
    }).length,
    groups: Object.keys(groupedIncidents).length,
    open: incidents.filter(i => {
      if (!i) return false
      const state = safeGetValue(i.state)
      return !['Resolved', 'Closed', '6', '7'].includes(state)
    }).length,
    resolved: incidents.filter(i => {
      if (!i) return false
      const state = safeGetValue(i.state)
      return ['Resolved', 'Closed', '6', '7'].includes(state)
    }).length,
    avgResolutionTime: '2.3 days', // This would be calculated from actual data
    criticalIncidents: incidents.filter(i => {
      if (!i) return false
      const priority = safeGetValue(i.priority)
      return priority.toString().split(' ')[0] === '1'
    }).length
  }

  // Handle team selection
  const handleTeamClick = (teamName) => {
    const teamIncidents = groupedIncidents[teamName] || []
    setSelectedTeamIncidents(teamIncidents)
    setSelectedTeamName(teamName)
    setShowTeamDetails(true)
  }

  // Extract clean team name from ServiceNow assignment group data
  const extractTeamName = (groupData) => {
    if (!groupData) return 'Unassigned'
    
    // If it's a string, use it directly
    if (typeof groupData === 'string') {
      // Check if it looks like JSON
      if (groupData.includes('{') && groupData.includes('"name"')) {
        try {
          const parsed = JSON.parse(groupData)
          return parsed.name || parsed.display_value || parsed.value || 'Unknown Team'
        } catch (e) {
          // If parsing fails, try to extract name with regex
          const nameMatch = groupData.match(/"name":"([^"]*)"/)
          if (nameMatch) return nameMatch[1]
          return 'Unknown Team'
        }
      }
      return groupData
    }
    
    // If it's an object, extract the name
    if (typeof groupData === 'object' && groupData !== null) {
      return groupData.name || groupData.display_value || groupData.value || 'Unknown Team'
    }
    
    return 'Unknown Team'
  }

  // Clean team name function
  const cleanTeamName = (teamName) => {
    if (!teamName || teamName === 'Unassigned') return teamName
    
    // First extract the actual team name if it's ServiceNow data
    const extractedName = extractTeamName(teamName)
    
    // Remove common ServiceNow prefixes/suffixes and clean up
    let cleaned = extractedName
      .replace(/^(Group|Team|Support|IT)\s*/i, '') // Remove common prefixes
      .replace(/\s*(Group|Team|Support)$/i, '') // Remove common suffixes
      .replace(/\s*-\s*.*$/, '') // Remove everything after dash
      .replace(/\s*\(.*\)$/, '') // Remove content in parentheses
      .replace(/\s*\[.*\]$/, '') // Remove content in brackets
      .trim()
    
    // If cleaning made it empty, use original extracted name
    if (!cleaned) cleaned = extractedName
    
    // Capitalize first letter of each word
    return cleaned.replace(/\b\w/g, l => l.toUpperCase())
  }

  // Get team statistics
  const getTeamStats = () => {
    return Object.entries(groupedIncidents)
      .filter(([teamName, teamIncidents]) => {
        // Filter out empty teams or teams with no incidents
        return teamName && teamIncidents && teamIncidents.length > 0
      })
      .map(([teamName, teamIncidents]) => {
        const total = teamIncidents.length
        const critical = teamIncidents.filter(i => {
          const priority = safeGetValue(i.priority)
          return priority.toString().split(' ')[0] === '1'
        }).length
        const high = teamIncidents.filter(i => {
          const priority = safeGetValue(i.priority)
          return ['1', '2'].includes(priority.toString().split(' ')[0])
        }).length
        const open = teamIncidents.filter(i => {
          const state = safeGetValue(i.state)
          return !['Resolved', 'Closed', '6', '7'].includes(state)
        }).length
        
        return {
          name: teamName,
          displayName: cleanTeamName(teamName),
          total,
          critical,
          high,
          open,
          resolved: total - open
        }
      })
      .sort((a, b) => b.total - a.total) // Sort by total incidents descending
  }
  
  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <Loader2 className="w-12 h-12 animate-spin text-primary-500" />
      </div>
    )
  }
  
  if (error) {
    return (
      <div className="card bg-red-500/10 border-red-500">
        <div className="flex items-center space-x-3">
          <AlertCircle className="w-6 h-6 text-red-500" />
          <p className="text-red-400">{error}</p>
        </div>
      </div>
    )
  }
  
  return (
    <div className="space-y-6">
      {/* Professional Header */}
      <div className="gradient-bg rounded-2xl p-6 shadow-2xl relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-blue-600/20 to-purple-600/20"></div>
        <div className="relative z-10">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="bg-white/10 p-3 rounded-xl">
                <Shield className="w-8 h-8" />
              </div>
              <div>
                <h1 className="text-3xl font-bold">ServiceNow Command Center</h1>
                <p className="text-lg opacity-90">Real-time incident monitoring and intelligent resolution</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <button
                onClick={fetchIncidents}
                className="p-2 rounded-lg bg-white/10 hover:bg-white/20 transition-all"
                title="Refresh Data"
              >
                <RefreshCw className="w-5 h-5" />
              </button>
              <button
                onClick={() => setShowSettings(!showSettings)}
                className="p-2 rounded-lg bg-white/10 hover:bg-white/20 transition-all"
                title="Settings"
              >
                <Settings className="w-5 h-5" />
              </button>
            </div>
          </div>
          
          {/* Quick Stats in Header */}
          <div className="grid grid-cols-4 gap-4 mt-6">
            <div className="bg-white/10 rounded-lg p-3 text-center">
              <div className="text-2xl font-bold">{stats.total}</div>
              <div className="text-sm opacity-75">Total Incidents</div>
            </div>
            <div className="bg-red-500/20 rounded-lg p-3 text-center">
              <div className="text-2xl font-bold text-red-400">{stats.criticalIncidents}</div>
              <div className="text-sm opacity-75">Critical (P1)</div>
            </div>
            <div className="bg-orange-500/20 rounded-lg p-3 text-center">
              <div className="text-2xl font-bold text-orange-400">{stats.open}</div>
              <div className="text-sm opacity-75">Open</div>
            </div>
            <div className="bg-green-500/20 rounded-lg p-3 text-center">
              <div className="text-2xl font-bold text-green-400">{stats.resolved}</div>
              <div className="text-sm opacity-75">Resolved</div>
            </div>
          </div>
        </div>
      </div>
      
      {/* Settings Panel */}
      {showSettings && (
        <div className="card bg-gradient-to-br from-primary-900/50 to-purple-900/50 border-primary-500">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-semibold flex items-center space-x-2">
              <Settings className="w-5 h-5" />
              <span>Settings</span>
            </h3>
            <button
              onClick={() => setShowSettings(false)}
              className="text-gray-400 hover:text-white"
            >
              ✕
            </button>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Incident Count Selector */}
            <div>
              <label className="block text-sm font-semibold mb-2 text-gray-300">
                📊 Number of Incidents to Fetch
              </label>
              <select
                value={incidentCount === 'custom' ? 'custom' : incidentCount}
                onChange={(e) => {
                  const val = e.target.value
                  if (val === 'custom') {
                    setIncidentCount('custom')
                  } else {
                    setIncidentCount(Number(val))
                    setCustomCount('')
                  }
                }}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 focus:outline-none focus:border-primary-500 text-white"
              >
                <option value={10}>10 incidents</option>
                <option value={25}>25 incidents</option>
                <option value={50}>50 incidents</option>
                <option value={100}>100 incidents</option>
                <option value={200}>200 incidents</option>
                <option value={500}>500 incidents</option>
                <option value={1000}>1,000 incidents</option>
                <option value={5000}>5,000 incidents</option>
                <option value={10000}>10,000 incidents</option>
                <option value="custom">Custom...</option>
              </select>
              {incidentCount === 'custom' && (
                <input
                  type="number"
                  value={customCount}
                  onChange={(e) => setCustomCount(e.target.value)}
                  onBlur={(e) => {
                    const val = Number(e.target.value)
                    if (val > 0) setIncidentCount(val)
                  }}
                  placeholder="Enter custom count (e.g., 100000)"
                  className="w-full mt-2 bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 focus:outline-none focus:border-primary-500 text-white"
                  min="1"
                  max="100000"
                />
              )}
              <p className="text-xs text-gray-400 mt-2">Current: {incidentCount === 'custom' ? customCount || 'Enter value' : incidentCount} incidents</p>
            </div>
            
            {/* LLM Model Selector */}
            <div>
              <label className="block text-sm font-semibold mb-2 text-gray-300">
                🤖 LLM Model
              </label>
              <select
                value={llmModel === 'custom' ? 'custom' : llmModel}
                onChange={(e) => {
                  const val = e.target.value
                  if (val === 'custom') {
                    setLlmModel('custom')
                  } else {
                    setLlmModel(val)
                    setCustomModel('')
                    localStorage.setItem('llmModel', val)
                  }
                }}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 focus:outline-none focus:border-primary-500 text-white"
              >
                <option value="llama3.2:1b">Llama 3.2 1B (Fast)</option>
                <option value="llama3.2:3b">Llama 3.2 3B (Balanced)</option>
                <option value="llama3.1:8b">Llama 3.1 8B (Powerful)</option>
                <option value="llama3:8b">Llama 3 8B</option>
                <option value="mistral:7b">Mistral 7B</option>
                <option value="phi3:mini">Phi-3 Mini</option>
                <option value="gemma:7b">Gemma 7B</option>
                <option value="qwen2.5:7b">Qwen 2.5 7B</option>
                <option value="custom">Custom Model...</option>
              </select>
              {llmModel === 'custom' && (
                <input
                  type="text"
                  value={customModel}
                  onChange={(e) => setCustomModel(e.target.value)}
                  onBlur={(e) => {
                    const val = e.target.value.trim()
                    if (val) {
                      setLlmModel(val)
                      localStorage.setItem('llmModel', val)
                    }
                  }}
                  placeholder="Enter model name (e.g., llama3:70b)"
                  className="w-full mt-2 bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 focus:outline-none focus:border-primary-500 text-white"
                />
              )}
              <p className="text-xs text-gray-400 mt-2">Current: {llmModel === 'custom' ? customModel || 'Enter model name' : llmModel}</p>
            </div>
          </div>
          
          <div className="mt-4 flex items-center justify-end space-x-3">
            <button
              onClick={fetchIncidents}
              className="btn-primary flex items-center space-x-2"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Refresh Incidents</span>
            </button>
          </div>
        </div>
      )}

      {/* Professional Control Panel */}
      <div className="card">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <Filter className="w-6 h-6 text-primary-400" />
            <h2 className="text-xl font-semibold">Incident Control Panel</h2>
            <span className="bg-primary-500/20 text-primary-300 px-3 py-1 rounded-full text-sm">
              {stats.filtered} of {stats.total} incidents
            </span>
          </div>
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setViewMode('teams')}
              className={`px-3 py-2 rounded-lg transition-all text-sm font-medium ${viewMode === 'teams' ? 'bg-primary-500 text-white' : 'bg-gray-700 text-gray-300 hover:bg-gray-600'}`}
              title="Team Overview"
            >
              <Users className="w-4 h-4 inline mr-1" />
              Teams
            </button>
            <button
              onClick={() => setViewMode('cards')}
              className={`px-3 py-2 rounded-lg transition-all text-sm font-medium ${viewMode === 'cards' ? 'bg-primary-500 text-white' : 'bg-gray-700 text-gray-300 hover:bg-gray-600'}`}
              title="Card View"
            >
              <BarChart3 className="w-4 h-4 inline mr-1" />
              Cards
            </button>
            <button
              onClick={() => setViewMode('table')}
              className={`px-3 py-2 rounded-lg transition-all text-sm font-medium ${viewMode === 'table' ? 'bg-primary-500 text-white' : 'bg-gray-700 text-gray-300 hover:bg-gray-600'}`}
              title="Table View"
            >
              <FolderOpen className="w-4 h-4 inline mr-1" />
              List
            </button>
          </div>
        </div>

        {/* Advanced Filters */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
          {/* Search */}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search incidents..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-2 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-primary-500"
            />
          </div>

          {/* Assignment Group Filter */}
          <div>
            <select
              value={selectedGroup}
              onChange={(e) => setSelectedGroup(e.target.value)}
              className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-primary-500"
            >
              <option value="all">All Teams</option>
              {Array.from(new Set([
                ...(Array.isArray(assignmentGroups) ? assignmentGroups.map(g => typeof g === 'object' ? g.name : g) : []),
                ...Object.keys(groupedIncidents)
              ])).filter(group => {
                return group && group !== 'all' && typeof group === 'string' && group.trim() !== '' && !group.includes('{') && !group.includes('"')
              }).map(group => {
                const cleanName = cleanTeamName(group)
                return (
                  <option key={`group-${group}`} value={group}>
                    {cleanName}
                  </option>
                )
              })}
            </select>
          </div>

          {/* Priority Filter */}
          <div>
            <select
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value)}
              className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-primary-500"
            >
              <option value="all">All Priorities</option>
              <option value="1">P1 - Critical</option>
              <option value="2">P2 - High</option>
              <option value="3">P3 - Medium</option>
              <option value="4">P4 - Low</option>
            </select>
          </div>

          {/* State Filter */}
          <div>
            <select
              value={stateFilter}
              onChange={(e) => setStateFilter(e.target.value)}
              className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-primary-500"
            >
              <option value="all">All States</option>
              <option value="New">New</option>
              <option value="In Progress">In Progress</option>
              <option value="Resolved">Resolved</option>
              <option value="Closed">Closed</option>
            </select>
          </div>

          {/* Clear Filters */}
          <div>
            <button
              onClick={() => {
                setSearchTerm('')
                setSelectedGroup('all')
                setPriorityFilter('all')
                setStateFilter('all')
              }}
              className="w-full px-4 py-2 bg-gray-700 hover:bg-gray-600 rounded-lg transition-all text-gray-300"
            >
              Clear Filters
            </button>
          </div>
        </div>

        {/* Quick Action Buttons */}
        <div className="flex flex-wrap gap-3 mb-6">
          <button
            onClick={() => navigate('/analytics')}
            className="flex items-center space-x-2 px-4 py-2 bg-blue-500/20 text-blue-400 rounded-lg hover:bg-blue-500/30 transition-all"
          >
            <TrendingUp className="w-4 h-4" />
            <span>View Analytics</span>
          </button>
          <button
            onClick={() => navigate('/ask-ai')}
            className="flex items-center space-x-2 px-4 py-2 bg-purple-500/20 text-purple-400 rounded-lg hover:bg-purple-500/30 transition-all"
          >
            <Zap className="w-4 h-4" />
            <span>Ask AI</span>
          </button>
          <button
            onClick={() => navigate('/upload-sop')}
            className="flex items-center space-x-2 px-4 py-2 bg-green-500/20 text-green-400 rounded-lg hover:bg-green-500/30 transition-all"
          >
            <FolderOpen className="w-4 h-4" />
            <span>Upload SOP</span>
          </button>
        </div>
      </div>

      {/* Enhanced Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="card bg-gradient-to-br from-blue-500/20 to-blue-600/20 border-blue-500">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-300 text-sm font-medium">Active Teams</p>
              <p className="text-3xl font-bold mt-1">{stats.groups}</p>
              <p className="text-xs text-gray-400 mt-1">Assignment groups</p>
            </div>
            <Users className="w-10 h-10 text-blue-400" />
          </div>
        </div>
        
        <div className="card bg-gradient-to-br from-red-500/20 to-red-600/20 border-red-500">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-red-300 text-sm font-medium">High Priority</p>
              <p className="text-3xl font-bold mt-1 text-red-400">{stats.highPriority}</p>
              <p className="text-xs text-gray-400 mt-1">P1 & P2 incidents</p>
            </div>
            <AlertCircle className="w-10 h-10 text-red-400" />
          </div>
        </div>
        
        <div className="card bg-gradient-to-br from-orange-500/20 to-orange-600/20 border-orange-500">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-orange-300 text-sm font-medium">Avg Resolution</p>
              <p className="text-3xl font-bold mt-1 text-orange-400">{stats.avgResolutionTime}</p>
              <p className="text-xs text-gray-400 mt-1">Time to resolve</p>
            </div>
            <Clock className="w-10 h-10 text-orange-400" />
          </div>
        </div>
        
        <div className="card bg-gradient-to-br from-green-500/20 to-green-600/20 border-green-500">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-green-300 text-sm font-medium">Resolution Rate</p>
              <p className="text-3xl font-bold mt-1 text-green-400">
                {stats.total > 0 ? Math.round((stats.resolved / stats.total) * 100) : 0}%
              </p>
              <p className="text-xs text-gray-400 mt-1">Incidents resolved</p>
            </div>
            <CheckCircle2 className="w-10 h-10 text-green-400" />
          </div>
        </div>
      </div>
      
      {/* Professional Team Overview or Incident Display */}
      <div className="card">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold flex items-center space-x-3">
            <Activity className="w-6 h-6 text-primary-400" />
            <span>
              {viewMode === 'teams' ? 'Team Performance Overview' : 'Incident Overview'}
            </span>
            {viewMode !== 'teams' && filteredIncidents.length !== incidents.length && (
              <span className="bg-yellow-500/20 text-yellow-300 px-3 py-1 rounded-full text-sm">
                Filtered: {filteredIncidents.length} incidents
              </span>
            )}
          </h2>
          <div className="text-sm text-gray-400">
            Last updated: {new Date().toLocaleTimeString()}
          </div>
        </div>

        {viewMode === 'teams' ? (
          /* Professional Team Overview */
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {getTeamStats().map((team) => (
              <div
                key={team.name}
                className="bg-gradient-to-br from-gray-800/50 to-gray-900/50 rounded-xl p-6 hover:from-gray-700/50 hover:to-gray-800/50 transition-all cursor-pointer border border-gray-700 hover:border-primary-500 group"
                onClick={() => handleTeamClick(team.name)}
              >
                <div className="flex items-center justify-between mb-4">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-lg font-semibold text-primary-400 group-hover:text-primary-300 truncate">
                      {team.displayName}
                    </h3>
                    {team.displayName !== team.name && (
                      <p className="text-xs text-gray-500 truncate mt-1" title={team.name}>
                        {team.name}
                      </p>
                    )}
                  </div>
                  <ArrowRight className="w-5 h-5 text-gray-500 group-hover:text-primary-400 transition-colors flex-shrink-0 ml-2" />
                </div>
                
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div className="text-center">
                    <div className="text-3xl font-bold text-white">{team.total}</div>
                    <div className="text-xs text-gray-400">Total</div>
                  </div>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-orange-400">{team.open}</div>
                    <div className="text-xs text-gray-400">Open</div>
                  </div>
                </div>
                
                <div className="space-y-2">
                  {team.critical > 0 && (
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-red-400">🔴 Critical (P1)</span>
                      <span className="font-semibold text-red-400">{team.critical}</span>
                    </div>
                  )}
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-orange-400">⚠️ High Priority</span>
                    <span className="font-semibold text-orange-400">{team.high}</span>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-green-400">✅ Resolved</span>
                    <span className="font-semibold text-green-400">{team.resolved}</span>
                  </div>
                </div>
                
                <div className="mt-4 pt-3 border-t border-gray-700">
                  <div className="text-xs text-gray-400 text-center">
                    Click to view team incidents
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : filteredIncidents.length === 0 ? (
          <div className="text-center py-12">
            <Search className="w-16 h-16 mx-auto mb-4 text-gray-500" />
            <h3 className="text-xl font-semibold mb-2">No incidents found</h3>
            <p className="text-gray-400">Try adjusting your filters or search criteria</p>
          </div>
        ) : (
          <div className={viewMode === 'cards' ? 'grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4' : 'space-y-2'}>
            {filteredIncidents.map((incident) => {
              try {
                // Render incident safely
                
                if (viewMode === 'cards') {
                  return (
                    <div
                      key={incident.sys_id}
                      className="bg-gradient-to-br from-gray-800/50 to-gray-900/50 rounded-xl p-5 hover:from-gray-700/50 hover:to-gray-800/50 transition-all cursor-pointer border border-gray-700 hover:border-primary-500 group"
                      onClick={() => navigate(`/incident/${safeGetValue(incident.number)}`)}
                    >
                      <div className="flex items-start justify-between mb-3">
                        <div className="flex items-center space-x-2">
                          <span className={`px-2 py-1 rounded-full text-xs font-semibold border ${getPriorityClass(incident.priority)}`}>
                            P{safeGetValue(incident.priority).toString().split(' ')[0] || 'N/A'}
                          </span>
                          <span className={`px-2 py-1 rounded text-xs text-white ${getStateClass(incident.state)}`}>
                            {safeGetValue(incident.state) || 'Unknown'}
                          </span>
                        </div>
                        <ArrowRight className="w-4 h-4 text-gray-500 group-hover:text-primary-400 transition-colors" />
                      </div>
                      
                      <h4 className="text-primary-400 font-semibold text-lg mb-2 group-hover:text-primary-300">
                        {safeGetValue(incident.number) || 'No Number'}
                      </h4>
                      
                      <p className="text-gray-300 mb-4 line-clamp-2">
                        {safeGetValue(incident.short_description) || 'No description available'}
                      </p>
                      
                      <div className="space-y-2 text-sm text-gray-400">
                        <div className="flex items-center space-x-2">
                          <Calendar className="w-4 h-4" />
                          <span>{safeGetValue(incident.sys_created_on).split(' ')[0] || 'Unknown date'}</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <Users className="w-4 h-4" />
                          <span className="truncate">{safeGetValue(incident.assignment_group) || 'Unassigned'}</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <FolderOpen className="w-4 h-4" />
                          <span className="truncate">{safeGetValue(incident.category) || 'No category'}</span>
                        </div>
                      </div>
                    </div>
                  )
                } else {
                  return (
                    <div
                      key={incident.sys_id}
                      className="flex items-center justify-between p-4 bg-gray-800/30 hover:bg-gray-700/50 rounded-lg cursor-pointer border border-gray-700 hover:border-primary-500 transition-all group"
                      onClick={() => navigate(`/incident/${safeGetValue(incident.number)}`)}
                    >
                      <div className="flex items-center space-x-4 flex-1">
                        <span className={`px-2 py-1 rounded-full text-xs font-semibold border ${getPriorityClass(incident.priority)}`}>
                          P{safeGetValue(incident.priority).toString().split(' ')[0] || 'N/A'}
                        </span>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center space-x-3">
                            <span className="font-semibold text-primary-400 group-hover:text-primary-300">
                              {safeGetValue(incident.number) || 'No Number'}
                            </span>
                            <span className="text-gray-300 truncate">
                              {safeGetValue(incident.short_description) || 'No description available'}
                            </span>
                          </div>
                          <div className="flex items-center space-x-4 text-sm text-gray-400 mt-1">
                            <span>{safeGetValue(incident.assignment_group) || 'Unassigned'}</span>
                            <span>•</span>
                            <span>{safeGetValue(incident.sys_created_on).split(' ')[0] || 'Unknown date'}</span>
                            <span>•</span>
                            <span>{safeGetValue(incident.category) || 'No category'}</span>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-3">
                        <span className={`px-2 py-1 rounded text-xs text-white ${getStateClass(incident.state)}`}>
                          {safeGetValue(incident.state) || 'Unknown'}
                        </span>
                        <Eye className="w-4 h-4 text-gray-500 group-hover:text-primary-400" />
                      </div>
                    </div>
                  )
                }
              } catch (error) {
                console.error('Error rendering incident:', error, incident)
                return (
                  <div key={incident.sys_id || Math.random()} className="card bg-red-500/10 border-red-500">
                    <p className="text-red-400">Error rendering incident: {error.message}</p>
                  </div>
                )
              }
            })}
          </div>
        )}
      </div>

      {/* Team Details Modal */}
      {showTeamDetails && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-gray-800 rounded-2xl max-w-6xl w-full max-h-[90vh] overflow-hidden">
            <div className="flex items-center justify-between p-6 border-b border-gray-700">
              <h2 className="text-2xl font-bold flex items-center space-x-3">
                <Users className="w-6 h-6 text-primary-400" />
                <span>{cleanTeamName(selectedTeamName)} - Incidents ({selectedTeamIncidents.length})</span>
              </h2>
              <button
                onClick={() => setShowTeamDetails(false)}
                className="p-2 rounded-lg bg-gray-700 hover:bg-gray-600 transition-all"
              >
                ✕
              </button>
            </div>
            <div className="p-6 overflow-y-auto max-h-[calc(90vh-120px)]">
              <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4">
                {selectedTeamIncidents.map((incident) => (
                  <div
                    key={incident.sys_id}
                    className="bg-gradient-to-br from-gray-700/50 to-gray-800/50 rounded-xl p-4 hover:from-gray-600/50 hover:to-gray-700/50 transition-all cursor-pointer border border-gray-600 hover:border-primary-500 group"
                    onClick={() => {
                      setShowTeamDetails(false)
                      navigate(`/incident/${safeGetValue(incident.number)}`)
                    }}
                  >
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex items-center space-x-2">
                        <span className={`px-2 py-1 rounded-full text-xs font-semibold border ${getPriorityClass(incident.priority)}`}>
                          P{safeGetValue(incident.priority).toString().split(' ')[0] || 'N/A'}
                        </span>
                        <span className={`px-2 py-1 rounded text-xs text-white ${getStateClass(incident.state)}`}>
                          {safeGetValue(incident.state) || 'Unknown'}
                        </span>
                      </div>
                      <ArrowRight className="w-4 h-4 text-gray-500 group-hover:text-primary-400 transition-colors" />
                    </div>
                    
                    <h4 className="text-primary-400 font-semibold mb-2 group-hover:text-primary-300">
                      {safeGetValue(incident.number) || 'No Number'}
                    </h4>
                    
                    <p className="text-gray-300 text-sm line-clamp-2 mb-3">
                      {safeGetValue(incident.short_description) || 'No description available'}
                    </p>
                    
                    <div className="text-xs text-gray-400">
                      📅 {safeGetValue(incident.sys_created_on).split(' ')[0] || 'Unknown date'}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Dashboard

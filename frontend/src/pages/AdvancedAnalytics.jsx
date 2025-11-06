import { useState, useEffect } from 'react'
import axios from 'axios'
import { TrendingUp, AlertTriangle, BarChart3, Loader2, Download, Info, Target, Users, Clock, Zap, CheckCircle } from 'lucide-react'

const AdvancedAnalytics = () => {
  const [trends, setTrends] = useState(null)
  const [priorityDist, setPriorityDist] = useState(null)
  const [loading, setLoading] = useState(true)
  const [days, setDays] = useState(7)
  
  useEffect(() => {
    fetchAnalytics()
  }, [days])
  
  const fetchAnalytics = async () => {
    try {
      setLoading(true)
      const [trendsRes, priorityRes] = await Promise.all([
        axios.get(`/api/analytics/trends?days=${days}`),
        axios.get('/api/analytics/priority-distribution')
      ])
      setTrends(trendsRes.data)
      setPriorityDist(priorityRes.data.priority_distribution)
    } catch (err) {
      console.error('Error fetching analytics:', err)
    } finally {
      setLoading(false)
    }
  }
  
  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <Loader2 className="w-12 h-12 animate-spin text-primary-500" />
      </div>
    )
  }
  
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="gradient-bg rounded-2xl p-8 text-center shadow-2xl">
        <h1 className="text-4xl font-bold mb-2">📊 ServiceNow Analytics Dashboard</h1>
        <p className="text-lg opacity-90">Understand your incident patterns, identify bottlenecks, and improve IT operations</p>
      </div>

      {/* What This Page Does - Info Box */}
      <div className="card bg-blue-500/10 border-blue-500">
        <div className="flex items-start space-x-3">
          <Info className="w-6 h-6 text-blue-400 flex-shrink-0 mt-1" />
          <div>
            <h3 className="font-semibold text-blue-400 mb-2">What This Dashboard Shows You</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-gray-300">
              <div>
                <p className="font-medium text-blue-300">📈 Incident Trends</p>
                <p className="text-sm">Track how many incidents occur over time to spot patterns</p>
              </div>
              <div>
                <p className="font-medium text-blue-300">🎯 Priority Analysis</p>
                <p className="text-sm">See which incidents need urgent attention (P1, P2, etc.)</p>
              </div>
              <div>
                <p className="font-medium text-blue-300">🔍 Problem Patterns</p>
                <p className="text-sm">Identify recurring issues to prevent future incidents</p>
              </div>
              <div>
                <p className="font-medium text-blue-300">👥 Team Workload</p>
                <p className="text-sm">Understand which teams handle the most incidents</p>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      {/* Time Range Selector */}
      <div className="card">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold flex items-center space-x-2">
              <Clock className="w-5 h-5" />
              <span>Analysis Period</span>
            </h2>
            <p className="text-sm text-gray-400 mt-1">Choose how far back to analyze your incidents</p>
          </div>
          <div className="flex space-x-2">
            {[
              { days: 7, label: 'Last Week' },
              { days: 14, label: 'Last 2 Weeks' },
              { days: 30, label: 'Last Month' }
            ].map(({ days: d, label }) => (
              <button
                key={d}
                onClick={() => setDays(d)}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  days === d
                    ? 'bg-primary-500 text-white'
                    : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
      </div>
      
      {/* Key Metrics Summary */}
      {trends && (
        <div>
          <h2 className="text-2xl font-bold mb-4 flex items-center space-x-2">
            <Target className="w-6 h-6" />
            <span>Key Performance Indicators</span>
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="card bg-gradient-to-br from-primary-500/20 to-primary-600/20 border-primary-500">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-primary-300 text-sm font-medium">📊 Total Incidents</p>
                  <p className="text-4xl font-bold mt-1">{trends.total_incidents}</p>
                  <p className="text-sm text-gray-400 mt-1">
                    In the last {days} days
                  </p>
                </div>
                <TrendingUp className="w-12 h-12 text-primary-400" />
              </div>
            </div>
            
            <div className="card bg-gradient-to-br from-blue-500/20 to-blue-600/20 border-blue-500">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-blue-300 text-sm font-medium">🔥 Most Common Issue</p>
                  <p className="text-2xl font-bold mt-1">
                    {Object.keys(trends.top_categories)[0] || 'N/A'}
                  </p>
                  <p className="text-sm text-gray-400">
                    {Object.values(trends.top_categories)[0] || 0} incidents ({((Object.values(trends.top_categories)[0] || 0) / trends.total_incidents * 100).toFixed(1)}%)
                  </p>
                </div>
                <BarChart3 className="w-12 h-12 text-blue-400" />
              </div>
            </div>
            
            <div className="card bg-gradient-to-br from-orange-500/20 to-orange-600/20 border-orange-500">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-orange-300 text-sm font-medium">⚡ Top Problem Pattern</p>
                  <p className="text-2xl font-bold mt-1 capitalize">
                    {Object.keys(trends.top_patterns)[0] || 'N/A'}
                  </p>
                  <p className="text-sm text-gray-400">
                    {Object.values(trends.top_patterns)[0] || 0} occurrences
                  </p>
                </div>
                <AlertTriangle className="w-12 h-12 text-orange-400" />
              </div>
            </div>
          </div>
        </div>
      )}
      
      {/* AI-Generated Insights */}
      {trends && trends.insights && trends.insights.length > 0 && (
        <div className="card">
          <h2 className="text-2xl font-bold mb-2 flex items-center space-x-2">
            <Zap className="w-6 h-6 text-yellow-400" />
            <span>AI-Generated Insights & Recommendations</span>
          </h2>
          <p className="text-gray-400 text-sm mb-4">
            Our AI analyzed your incident patterns and found these actionable insights:
          </p>
          <div className="space-y-3">
            {trends.insights.map((insight, idx) => (
              <div key={idx} className="bg-gradient-to-r from-yellow-500/10 to-orange-500/10 border border-yellow-500 rounded-lg p-4">
                <div className="flex items-start space-x-3">
                  <CheckCircle className="w-5 h-5 text-yellow-400 flex-shrink-0 mt-0.5" />
                  <p className="text-lg">{insight}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
      
      {/* Priority Distribution */}
      {priorityDist && (
        <div className="card">
          <h2 className="text-2xl font-bold mb-2 flex items-center space-x-2">
            <Target className="w-6 h-6" />
            <span>Incident Priority Breakdown</span>
          </h2>
          <p className="text-gray-400 text-sm mb-6">
            Understanding priority distribution helps you allocate resources effectively and identify if too many high-priority incidents indicate systemic issues.
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {Object.entries(priorityDist).map(([priority, incidents]) => {
              const priorityNum = priority.split(' ')[0] || priority
              const priorityLabels = {
                '1': { label: 'Critical', desc: 'Business stopped', color: 'bg-red-500/20 border-red-500 text-red-400' },
                '2': { label: 'High', desc: 'Major impact', color: 'bg-orange-500/20 border-orange-500 text-orange-400' },
                '3': { label: 'Medium', desc: 'Minor impact', color: 'bg-blue-500/20 border-blue-500 text-blue-400' },
                '4': { label: 'Low', desc: 'Minimal impact', color: 'bg-green-500/20 border-green-500 text-green-400' },
              }
              const info = priorityLabels[priorityNum] || { label: 'Unknown', desc: '', color: 'bg-gray-500/20 border-gray-500 text-gray-400' }
              
              return (
                <div key={priority} className={`rounded-lg p-4 border ${info.color}`}>
                  <div className="flex items-center justify-between mb-2">
                    <p className="text-sm font-medium">P{priorityNum} - {info.label}</p>
                    <AlertTriangle className="w-4 h-4" />
                  </div>
                  <p className="text-3xl font-bold mt-2">{incidents.length}</p>
                  <p className="text-sm opacity-75 mt-1">{info.desc}</p>
                </div>
              )
            })}
          </div>
        </div>
      )}
      
      {/* Category Breakdown */}
      {trends && trends.top_categories && (
        <div className="card">
          <h2 className="text-2xl font-bold mb-2 flex items-center space-x-2">
            <BarChart3 className="w-6 h-6" />
            <span>Most Common Issue Categories</span>
          </h2>
          <p className="text-gray-400 text-sm mb-6">
            These are the types of problems your users face most often. Focus on the top categories to make the biggest impact on user satisfaction.
          </p>
          <div className="space-y-4">
            {Object.entries(trends.top_categories).map(([category, count], index) => {
              const percentage = (count / trends.total_incidents) * 100
              const isTop = index === 0
              return (
                <div key={category} className={`p-3 rounded-lg ${isTop ? 'bg-primary-500/10 border border-primary-500' : 'bg-gray-800/50'}`}>
                  <div className="flex justify-between items-center mb-2">
                    <div className="flex items-center space-x-2">
                      {isTop && <span className="text-xs bg-primary-500 text-white px-2 py-1 rounded-full">TOP ISSUE</span>}
                      <span className="font-semibold text-lg">{category}</span>
                    </div>
                    <div className="text-right">
                      <span className="text-2xl font-bold">{count}</span>
                      <span className="text-gray-400 text-sm ml-2">({percentage.toFixed(1)}%)</span>
                    </div>
                  </div>
                  <div className="w-full bg-gray-700 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full transition-all ${isTop ? 'bg-primary-500' : 'bg-gradient-to-r from-blue-500 to-purple-500'}`}
                      style={{ width: `${percentage}%` }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}
      
      {/* Pattern Analysis */}
      {trends && trends.top_patterns && (
        <div className="card">
          <h2 className="text-2xl font-bold mb-6">🔍 Detected Patterns</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
            {Object.entries(trends.top_patterns).map(([pattern, count]) => (
              <div key={pattern} className="bg-purple-500/10 border border-purple-500 rounded-lg p-4 text-center">
                <p className="text-2xl font-bold">{count}</p>
                <p className="text-sm capitalize mt-1">{pattern}</p>
              </div>
            ))}
          </div>
        </div>
      )}
      
      {/* State Distribution */}
      {trends && trends.state_distribution && (
        <div className="card">
          <h2 className="text-2xl font-bold mb-6">📊 State Distribution</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(trends.state_distribution).map(([state, count]) => (
              <div key={state} className="bg-gray-800/50 rounded-lg p-4 text-center">
                <p className="text-3xl font-bold">{count}</p>
                <p className="text-sm text-gray-400 mt-1">{state}</p>
              </div>
            ))}
          </div>
        </div>
      )}
      
      {/* Assignment Groups */}
      {trends && trends.top_assignment_groups && (
        <div className="card">
          <h2 className="text-2xl font-bold mb-2 flex items-center space-x-2">
            <Users className="w-6 h-6" />
            <span>Team Workload Distribution</span>
          </h2>
          <p className="text-gray-400 text-sm mb-6">
            See which teams are handling the most incidents. This helps identify overloaded teams and opportunities for workload balancing.
          </p>
          <div className="space-y-3">
            {Object.entries(trends.top_assignment_groups).map(([group, count], index) => {
              const isOverloaded = index === 0
              const totalIncidents = Object.values(trends.top_assignment_groups).reduce((sum, c) => sum + c, 0)
              const percentage = (count / totalIncidents * 100).toFixed(1)
              
              return (
                <div key={group} className={`flex justify-between items-center rounded-lg p-4 ${isOverloaded ? 'bg-orange-500/10 border border-orange-500' : 'bg-gray-800/50'}`}>
                  <div className="flex items-center space-x-3">
                    {isOverloaded && <AlertTriangle className="w-5 h-5 text-orange-400" />}
                    <div>
                      <span className="font-semibold text-lg">{group}</span>
                      {isOverloaded && <span className="text-xs bg-orange-500 text-white px-2 py-1 rounded-full ml-2">HIGHEST LOAD</span>}
                      <p className="text-sm text-gray-400">{percentage}% of assigned incidents</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className="bg-primary-500 text-white px-4 py-2 rounded-full text-lg font-bold">
                      {count}
                    </span>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Action Items */}
      <div className="card bg-green-500/10 border-green-500">
        <div className="flex items-start space-x-3">
          <CheckCircle className="w-6 h-6 text-green-400 flex-shrink-0 mt-1" />
          <div>
            <h3 className="font-semibold text-green-400 mb-2">Recommended Actions Based on This Data</h3>
            <div className="space-y-2 text-gray-300">
              <p>• <strong>Focus on top categories:</strong> Create SOPs and training for your most common issue types</p>
              <p>• <strong>Balance team workload:</strong> Consider redistributing incidents if one team is overloaded</p>
              <p>• <strong>Monitor priority trends:</strong> Too many P1/P2 incidents may indicate systemic problems</p>
              <p>• <strong>Track patterns:</strong> Use recurring patterns to implement preventive measures</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default AdvancedAnalytics

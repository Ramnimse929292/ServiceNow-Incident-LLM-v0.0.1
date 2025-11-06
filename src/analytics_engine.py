"""
Advanced Analytics Engine for ServiceNow Incidents
Provides root cause analysis, trend detection, and similarity matching
"""

from collections import Counter, defaultdict
from datetime import datetime, timedelta
from typing import List, Dict, Any
import re


class IncidentAnalytics:
    """Advanced analytics for incident analysis"""
    
    def __init__(self):
        self.common_patterns = {
            'timeout': ['timeout', 'timed out', 'connection timeout', 'response timeout'],
            'memory': ['out of memory', 'memory leak', 'heap space', 'memory error'],
            'disk': ['disk full', 'no space', 'disk space', 'storage full'],
            'network': ['network', 'connection refused', 'unreachable', 'dns'],
            'authentication': ['auth', 'login', 'password', 'credential', 'unauthorized'],
            'performance': ['slow', 'performance', 'latency', 'degraded'],
            'database': ['database', 'sql', 'query', 'db connection', 'deadlock'],
            'api': ['api', 'rest', 'endpoint', 'service unavailable'],
        }
    
    def analyze_incident(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive incident analysis"""
        description = f"{incident.get('short_description', '')} {incident.get('description', '')}".lower()
        
        analysis = {
            'incident_number': incident.get('number'),
            'priority': incident.get('priority'),
            'state': incident.get('state'),
            'category': incident.get('category'),
            'detected_patterns': self._detect_patterns(description),
            'severity_score': self._calculate_severity(incident),
            'keywords': self._extract_keywords(description),
            'impact_assessment': self._assess_impact(incident),
        }
        
        return analysis
    
    def suggest_root_causes(self, incident: Dict[str, Any], historical_incidents: List[Dict]) -> List[Dict]:
        """Suggest probable root causes based on patterns"""
        description = f"{incident.get('short_description', '')} {incident.get('description', '')}".lower()
        patterns = self._detect_patterns(description)
        
        root_causes = []
        
        # Pattern-based root causes
        if 'timeout' in patterns:
            root_causes.append({
                'cause': 'Network or Service Timeout',
                'confidence': 'High',
                'description': 'Connection timeout detected. Possible causes: network congestion, service overload, or firewall issues.',
                'recommendations': [
                    'Check network connectivity',
                    'Verify service health',
                    'Review firewall rules',
                    'Check for DDoS attacks'
                ]
            })
        
        if 'memory' in patterns:
            root_causes.append({
                'cause': 'Memory Resource Exhaustion',
                'confidence': 'High',
                'description': 'Memory-related issue detected. Possible memory leak or insufficient resources.',
                'recommendations': [
                    'Check memory usage trends',
                    'Review application logs for memory leaks',
                    'Consider increasing memory allocation',
                    'Restart affected services'
                ]
            })
        
        if 'database' in patterns:
            root_causes.append({
                'cause': 'Database Performance Issue',
                'confidence': 'High',
                'description': 'Database-related problem detected. Could be slow queries, deadlocks, or connection issues.',
                'recommendations': [
                    'Review slow query logs',
                    'Check for deadlocks',
                    'Verify database connection pool',
                    'Analyze query execution plans'
                ]
            })
        
        if 'authentication' in patterns:
            root_causes.append({
                'cause': 'Authentication/Authorization Failure',
                'confidence': 'High',
                'description': 'Authentication issue detected. Credentials may be expired or incorrect.',
                'recommendations': [
                    'Verify credentials',
                    'Check password expiry',
                    'Review access permissions',
                    'Check SSO/LDAP connectivity'
                ]
            })
        
        # Historical pattern matching
        similar_incidents = self.find_similar_incidents(incident, historical_incidents, limit=5)
        if similar_incidents:
            historical_causes = self._extract_historical_causes(similar_incidents)
            if historical_causes:
                root_causes.append({
                    'cause': 'Historical Pattern Match',
                    'confidence': 'Medium',
                    'description': f'Similar incidents found: {len(similar_incidents)} cases',
                    'recommendations': historical_causes
                })
        
        return root_causes
    
    def suggest_next_steps(self, incident: Dict[str, Any], root_causes: List[Dict]) -> List[str]:
        """Recommend next steps for resolution"""
        steps = []
        priority = incident.get('priority', '3')
        
        # Priority-based steps
        if priority in ['1', '1 - Critical']:
            steps.append('🚨 CRITICAL: Engage on-call engineer immediately')
            steps.append('📞 Notify incident manager and stakeholders')
        
        # Pattern-based steps
        description = f"{incident.get('short_description', '')} {incident.get('description', '')}".lower()
        patterns = self._detect_patterns(description)
        
        if 'timeout' in patterns:
            steps.extend([
                '1. Check service health dashboard',
                '2. Review recent deployments or changes',
                '3. Analyze network latency metrics',
                '4. Check load balancer configuration'
            ])
        
        if 'memory' in patterns:
            steps.extend([
                '1. Check current memory usage',
                '2. Review heap dump if available',
                '3. Restart service if memory > 90%',
                '4. Schedule memory profiling'
            ])
        
        if 'database' in patterns:
            steps.extend([
                '1. Check database connection status',
                '2. Review active queries and locks',
                '3. Analyze slow query log',
                '4. Verify database backup status'
            ])
        
        # Generic steps if no specific pattern
        if not steps:
            steps.extend([
                '1. Gather detailed logs and error messages',
                '2. Check recent system changes',
                '3. Verify service dependencies',
                '4. Review monitoring dashboards',
                '5. Engage appropriate support team'
            ])
        
        return steps
    
    def find_similar_incidents(self, incident: Dict[str, Any], all_incidents: List[Dict], limit: int = 5) -> List[Dict]:
        """Find similar incidents using keyword matching"""
        current_desc = f"{incident.get('short_description', '')} {incident.get('description', '')}".lower()
        current_keywords = set(self._extract_keywords(current_desc))
        
        similarities = []
        
        for other in all_incidents:
            if other.get('number') == incident.get('number'):
                continue
            
            other_desc = f"{other.get('short_description', '')} {other.get('description', '')}".lower()
            other_keywords = set(self._extract_keywords(other_desc))
            
            # Calculate Jaccard similarity
            if current_keywords and other_keywords:
                intersection = len(current_keywords & other_keywords)
                union = len(current_keywords | other_keywords)
                similarity = intersection / union if union > 0 else 0
                
                if similarity > 0.2:  # Threshold
                    similarities.append({
                        'incident': other,
                        'similarity_score': similarity,
                        'matching_keywords': list(current_keywords & other_keywords)
                    })
        
        # Sort by similarity and return top matches
        similarities.sort(key=lambda x: x['similarity_score'], reverse=True)
        return similarities[:limit]
    
    def detect_duplicates(self, incident: Dict[str, Any], all_incidents: List[Dict]) -> List[Dict]:
        """Detect potential duplicate incidents"""
        similar = self.find_similar_incidents(incident, all_incidents, limit=10)
        
        # High similarity threshold for duplicates
        duplicates = [s for s in similar if s['similarity_score'] > 0.6]
        
        return duplicates
    
    def generate_trend_report(self, incidents: List[Dict], days: int = 7) -> Dict[str, Any]:
        """Generate trend analysis report"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Filter recent incidents
        recent_incidents = []
        for inc in incidents:
            try:
                created = datetime.strptime(inc.get('sys_created_on', '')[:10], '%Y-%m-%d')
                if created >= cutoff_date:
                    recent_incidents.append(inc)
            except:
                pass
        
        # Analyze trends
        categories = Counter()
        priorities = Counter()
        states = Counter()
        patterns = Counter()
        assignment_groups = Counter()
        
        for inc in recent_incidents:
            categories[inc.get('category', 'Unknown')] += 1
            priorities[inc.get('priority', 'Unknown')] += 1
            states[inc.get('state', 'Unknown')] += 1
            assignment_groups[inc.get('assignment_group', 'Unassigned')] += 1
            
            desc = f"{inc.get('short_description', '')} {inc.get('description', '')}".lower()
            detected = self._detect_patterns(desc)
            for pattern in detected:
                patterns[pattern] += 1
        
        report = {
            'period': f'Last {days} days',
            'total_incidents': len(recent_incidents),
            'top_categories': dict(categories.most_common(5)),
            'priority_distribution': dict(priorities),
            'state_distribution': dict(states),
            'top_patterns': dict(patterns.most_common(5)),
            'top_assignment_groups': dict(assignment_groups.most_common(5)),
            'insights': self._generate_insights(recent_incidents, patterns, categories)
        }
        
        return report
    
    def suggest_auto_closure(self, incident: Dict[str, Any], similar_incidents: List[Dict]) -> Dict[str, Any]:
        """Suggest if incident can be auto-closed"""
        state = incident.get('state', '')
        
        # Check if already resolved/closed
        if state in ['Resolved', 'Closed', '6', '7']:
            return {
                'can_auto_close': False,
                'reason': 'Incident already resolved or closed'
            }
        
        # Check for duplicates
        duplicates = [s for s in similar_incidents if s['similarity_score'] > 0.7]
        
        if duplicates:
            resolved_duplicates = [
                d for d in duplicates 
                if d['incident'].get('state') in ['Resolved', 'Closed', '6', '7']
            ]
            
            if resolved_duplicates:
                return {
                    'can_auto_close': True,
                    'confidence': 'High',
                    'reason': f'Found {len(resolved_duplicates)} resolved duplicate(s)',
                    'duplicate_incidents': [d['incident'].get('number') for d in resolved_duplicates[:3]],
                    'recommendation': 'Mark as duplicate and close with reference to resolved incident'
                }
        
        return {
            'can_auto_close': False,
            'reason': 'No sufficient evidence for auto-closure'
        }
    
    def generate_rca_report(self, incident: Dict[str, Any], root_causes: List[Dict], 
                           resolution_notes: str = '') -> str:
        """Generate Root Cause Analysis report"""
        report = f"""
# Root Cause Analysis Report

## Incident Details
- **Incident Number:** {incident.get('number', 'N/A')}
- **Short Description:** {incident.get('short_description', 'N/A')}
- **Priority:** {incident.get('priority', 'N/A')}
- **Category:** {incident.get('category', 'N/A')}
- **Created:** {incident.get('sys_created_on', 'N/A')}
- **Assignment Group:** {incident.get('assignment_group', 'N/A')}

## Problem Statement
{incident.get('description', 'No detailed description available')}

## Root Cause Analysis

"""
        
        for i, cause in enumerate(root_causes, 1):
            report += f"""
### {i}. {cause['cause']} (Confidence: {cause['confidence']})
**Description:** {cause['description']}

**Recommendations:**
"""
            for rec in cause['recommendations']:
                report += f"- {rec}\n"
            report += "\n"
        
        if resolution_notes:
            report += f"""
## Resolution
{resolution_notes}

"""
        
        report += f"""
## Prevention Measures
- Implement monitoring for early detection
- Update runbooks with resolution steps
- Schedule preventive maintenance
- Review and update related documentation

## Report Generated
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        return report
    
    # Helper methods
    
    def _detect_patterns(self, text: str) -> List[str]:
        """Detect common patterns in text"""
        detected = []
        for pattern_name, keywords in self.common_patterns.items():
            if any(keyword in text for keyword in keywords):
                detected.append(pattern_name)
        return detected
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract meaningful keywords"""
        # Remove common words
        stop_words = {'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'but', 'in', 'with', 'to', 'for', 'of', 'as', 'by'}
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = [w for w in words if len(w) > 3 and w not in stop_words]
        return keywords[:20]  # Top 20 keywords
    
    def _calculate_severity(self, incident: Dict[str, Any]) -> int:
        """Calculate severity score (1-10)"""
        priority = incident.get('priority', '4')
        score = 5  # Default
        
        if priority in ['1', '1 - Critical']:
            score = 10
        elif priority in ['2', '2 - High']:
            score = 8
        elif priority in ['3', '3 - Medium']:
            score = 5
        elif priority in ['4', '4 - Low']:
            score = 3
        
        return score
    
    def _assess_impact(self, incident: Dict[str, Any]) -> str:
        """Assess incident impact"""
        priority = incident.get('priority', '4')
        
        if priority in ['1', '1 - Critical']:
            return 'Critical - Business operations severely impacted'
        elif priority in ['2', '2 - High']:
            return 'High - Significant impact on operations'
        elif priority in ['3', '3 - Medium']:
            return 'Medium - Moderate impact on operations'
        else:
            return 'Low - Minimal impact on operations'
    
    def _extract_historical_causes(self, similar_incidents: List[Dict]) -> List[str]:
        """Extract resolution patterns from similar incidents"""
        causes = []
        for sim in similar_incidents[:3]:
            resolution = sim['incident'].get('resolution_notes', '')
            if resolution:
                causes.append(f"Similar incident {sim['incident'].get('number')}: {resolution[:100]}")
        return causes
    
    def _generate_insights(self, incidents: List[Dict], patterns: Counter, categories: Counter) -> List[str]:
        """Generate actionable insights"""
        insights = []
        
        if patterns:
            top_pattern = patterns.most_common(1)[0]
            insights.append(f"🔍 Most common issue: {top_pattern[0].title()} ({top_pattern[1]} incidents)")
        
        if categories:
            top_category = categories.most_common(1)[0]
            insights.append(f"📊 Top category: {top_category[0]} ({top_category[1]} incidents)")
        
        high_priority = len([i for i in incidents if i.get('priority') in ['1', '2', '1 - Critical', '2 - High']])
        if high_priority > len(incidents) * 0.3:
            insights.append(f"⚠️ High priority incidents: {high_priority} ({high_priority/len(incidents)*100:.1f}%)")
        
        return insights

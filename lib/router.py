"""
Agent Router - Determines which agent should act based on workspace state.
Maps roles to actions and trigger conditions. Depends on workspace_config for load_config.
"""
import yaml
from typing import List, Dict, Optional, Any
from pathlib import Path


class AgentRouter:
    """Routes workspace events to appropriate agents."""
    
    def __init__(self, config=None, config_path: str = None):
        if isinstance(config, dict):
            self.config = config
        elif config_path:
            self.config = self._load_config(config_path)
        elif isinstance(config, str):
            self.config = self._load_config(config)
        else:
            from workspace_config import load_config
            self.config = load_config()
        self.agent_configs = self.config.get('agents', {})
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file."""
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def determine_agent_for_approval(self, approval: Dict[str, Any]) -> Optional[str]:
        """Determine which agent should respond to an approval request. Uses only role names from config/roles.yml."""
        requested_from = approval.get('requested_from', '').strip()
        requested_lower = requested_from.lower()

        role_mapping = {
            'Designer': 'designer',
            'Tech Approver': 'tech_approver',
            'Planner': 'planner',
            'Cost Analyst': 'cost_analyst',
            'Lead Engineer': 'lead_engineer',
            'CEO': 'ceo',
            'Junior Engineer 1': 'junior_engineer_1',
            'Junior Engineer 2': 'junior_engineer_2',
        }

        for role_name, agent_key in role_mapping.items():
            if role_name.lower() in requested_lower and agent_key in self.agent_configs:
                return agent_key

        if 'tech approver' in requested_lower:
            return 'tech_approver' if 'tech_approver' in self.agent_configs else None
        if 'designer' in requested_lower:
            return 'designer' if 'designer' in self.agent_configs else None
        if 'planner' in requested_lower:
            return 'planner' if 'planner' in self.agent_configs else None
        if 'cost analyst' in requested_lower:
            return 'cost_analyst' if 'cost_analyst' in self.agent_configs else None
        if 'lead engineer' in requested_lower or 'engineer' in requested_lower:
            return 'lead_engineer' if 'lead_engineer' in self.agent_configs else None
        if 'ceo' in requested_lower:
            return 'ceo' if 'ceo' in self.agent_configs else None
        if 'junior engineer 1' in requested_lower or 'junior-engineer-1' in requested_lower:
            return 'junior_engineer_1' if 'junior_engineer_1' in self.agent_configs else None
        if 'junior engineer 2' in requested_lower or 'junior-engineer-2' in requested_lower:
            return 'junior_engineer_2' if 'junior_engineer_2' in self.agent_configs else None
        if 'junior engineer' in requested_lower or 'junior-engineer' in requested_lower:
            return 'junior_engineer_1' if 'junior_engineer_1' in self.agent_configs else None

        return None
    
    def determine_agent_for_task_completion(self, work_log_entry: Dict[str, Any], parsed_data: Dict[str, Any]) -> Optional[str]:
        """Determine which agent should act after a task completion."""
        role = work_log_entry.get('role', '')
        status = work_log_entry.get('status', '')
        task = work_log_entry.get('task', '')
        task_lower = task.lower()
        role_lower = role.lower()

        # Check if task is completed
        if '✅ COMPLETED' not in status and '✅' not in status:
            return None

        if 'designer' in role_lower and 'architecture' in task_lower and 'approved' in task_lower:
            return 'lead_engineer'

        if 'designer' in role_lower and 'architecture' in task_lower and 'design' in task_lower:
            return 'tech_approver' if 'tech_approver' in self.agent_configs else None

        if 'planner' in role_lower and 'requirements' in task_lower:
            return 'designer' if 'designer' in self.agent_configs else None

        if 'tech approver' in role_lower and 'approve' in task_lower and 'architecture' in task_lower:
            return 'lead_engineer'

        if 'tech approver' in role_lower and 'technology stack' in task_lower:
            return 'designer' if 'designer' in self.agent_configs else None

        return None
    
    def determine_agent_for_blocker_resolution(self, blocker: Dict[str, Any], parsed_data: Dict[str, Any]) -> Optional[str]:
        """Determine which agent should act when a blocker is resolved."""
        return None
    
    def check_trigger_conditions(self, agent_key: str, parsed_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check if trigger conditions are met for an agent."""
        if agent_key not in self.agent_configs:
            return []
        
        agent_config = self.agent_configs[agent_key]
        trigger_on = agent_config.get('trigger_on', [])
        triggers = []
        seen_approval_ids = set()
        
        # Check approval requests (general)
        if 'approval_request' in trigger_on:
            approvals = parsed_data.get('approval_requests', [])
            for approval in approvals:
                agent_for_approval = self.determine_agent_for_approval(approval)
                if agent_for_approval == agent_key:
                    approval_id = approval.get('approval_id')
                    if approval_id not in seen_approval_ids:
                        triggers.append({
                            'type': 'approval_request',
                            'item': approval,
                            'item_id': approval_id
                        })
                        seen_approval_ids.add(approval_id)
        
        # Check architecture review
        if 'architecture_review' in trigger_on:
            approvals = parsed_data.get('approval_requests', [])
            for approval in approvals:
                if 'architecture' in approval.get('type', '').lower():
                    agent_for_approval = self.determine_agent_for_approval(approval)
                    if agent_for_approval == agent_key:
                        approval_id = approval.get('approval_id')
                        if approval_id in seen_approval_ids:
                            triggers = [t for t in triggers if t.get('item_id') != approval_id]
                        triggers.append({
                            'type': 'architecture_review',
                            'item': approval,
                            'item_id': approval_id
                        })
                        seen_approval_ids.add(approval_id)
        
        if 'requirements_ready' in trigger_on:
            work_log = parsed_data.get('recent_work_log', [])
            for entry in work_log:
                r = entry.get('role', '')
                if 'Planner' in r and 'requirements' in entry.get('task', '').lower():
                    if '✅' in entry.get('status', ''):
                        triggers.append({
                            'type': 'requirements_ready',
                            'item': entry,
                            'item_id': f"work_log_{entry.get('timestamp', '')}"
                        })
                        break

        if 'architecture_approved' in trigger_on:
            work_log = parsed_data.get('recent_work_log', [])
            for entry in work_log:
                r = entry.get('role', '')
                if 'Tech Approver' in r and 'approve' in entry.get('task', '').lower():
                    if 'architecture' in entry.get('task', '').lower() and '✅' in entry.get('status', ''):
                        triggers.append({
                            'type': 'architecture_approved',
                            'item': entry,
                            'item_id': f"work_log_{entry.get('timestamp', '')}"
                        })
                        break

        if 'cto_feedback' in trigger_on:
            work_log = parsed_data.get('recent_work_log', [])
            for entry in work_log:
                r = entry.get('role', '')
                if 'Tech Approver' in r:
                    if '✅' in entry.get('status', '') or '🔄' in entry.get('status', ''):
                        triggers.append({
                            'type': 'cto_feedback',
                            'item': entry,
                            'item_id': f"work_log_{entry.get('timestamp', '')}"
                        })
                        break
        
        # Check implementation ready
        if 'implementation_ready' in trigger_on:
            project_status = parsed_data.get('project_status', {})
            current_phase = project_status.get('current_phase', '')
            if 'implementation' in current_phase.lower() or 'planning' in current_phase.lower():
                triggers.append({
                    'type': 'implementation_ready',
                    'item': project_status,
                    'item_id': 'project_status'
                })
        
        # Deduplicate by item_id
        seen_ids = set()
        deduplicated_triggers = []
        for trigger in triggers:
            item_id = trigger.get('item_id')
            if item_id:
                if item_id in seen_ids:
                    continue
                seen_ids.add(item_id)
            deduplicated_triggers.append(trigger)
        
        return deduplicated_triggers
    
    def find_agents_to_trigger(self, parsed_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find all agents that should be triggered based on workspace state."""
        agents_to_trigger = []
        for agent_key in self.agent_configs.keys():
            triggers = self.check_trigger_conditions(agent_key, parsed_data)
            if triggers:
                agent_config = self.agent_configs[agent_key]
                agents_to_trigger.append({
                    'agent_key': agent_key,
                    'role_name': agent_config.get('role_name', agent_key),
                    'triggers': triggers
                })
        return agents_to_trigger
    
    def get_agent_config(self, agent_key: str) -> Optional[Dict[str, Any]]:
        """Get configuration for a specific agent."""
        return self.agent_configs.get(agent_key)

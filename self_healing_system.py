import time
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
from crewai import Crew, Process
from github_integration import GitHubIntegration
from agents import (
    create_monitor_agent,
    create_analyzer_agent,
    create_fixer_agent,
    create_security_agent,
    create_pr_agent,
)
from tasks import (
    create_monitor_task,
    create_analyzer_task,
    create_fixer_task,
    create_security_task,
    create_pr_task,
)
from config import Config


class SelfHealingSystem:
    def __init__(self):
        if not Config.validate():
            raise ValueError("Configuration validation failed. Check your .env file.")
        self.github = GitHubIntegration()
        self.processed_issues = set()
        self.monitor_agent = create_monitor_agent()
        self.analyzer_agent = create_analyzer_agent()
        self.fixer_agent = create_fixer_agent()
        self.security_agent = create_security_agent()
        self.pr_agent = create_pr_agent()
    
    def collect_github_data(self) -> Dict[str, Any]:
        print("Collecting GitHub data...")
        failed_workflows = self.github.get_failed_workflows(limit=5)
        open_issues = self.github.get_open_issues()
        for workflow in failed_workflows:
            workflow_id = workflow["id"]
            logs = self.github.get_workflow_logs(workflow_id)
            workflow["logs"] = logs
        return {
            "failed_workflows": failed_workflows,
            "open_issues": open_issues,
        }
    
    def process_issue(self, issue_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        issue_id = issue_data.get("id")
        issue_type = issue_data.get("type")
        issue_key = f"{issue_type}_{issue_id}"
        if issue_key in self.processed_issues:
            print(f"Skipping already processed issue: {issue_key}")
            return None
        print(f"\n{'='*60}")
        print(f"Processing {issue_type} #{issue_id}")
        print(f"{'='*60}\n")
        try:
            print("Step 1: Analyzing issue...")
            analyzer_task = create_analyzer_task(self.analyzer_agent, issue_data)
            analyzer_crew = Crew(
                agents=[self.analyzer_agent],
                tasks=[analyzer_task],
                process=Process.sequential,
                verbose=True,
            )
            analysis_result = analyzer_crew.kickoff()
            analysis = str(analysis_result)
            print(f"\nAnalysis Result:\n{analysis}\n")
            if not Config.ENABLE_AUTO_FIX:
                print("Auto-fix is disabled. Skipping fix generation.")
                return None
            print("Step 2: Generating fix...")
            fixer_task = create_fixer_task(self.fixer_agent, analysis, issue_data)
            fixer_crew = Crew(
                agents=[self.fixer_agent],
                tasks=[fixer_task],
                process=Process.sequential,
                verbose=True,
            )
            fix_result = fixer_crew.kickoff()
            fix_code = str(fix_result)
            print(f"\nFix Result:\n{fix_code}\n")
            if not Config.ENABLE_SECURITY_AUDIT:
                print("Security audit is disabled. Skipping security check.")
                security_audit = "Security audit disabled"
            else:
                print("Step 3: Running security audit...")
                security_task = create_security_task(self.security_agent, fix_code, issue_data)
                security_crew = Crew(
                    agents=[self.security_agent],
                    tasks=[security_task],
                    process=Process.sequential,
                    verbose=True,
                )
                security_result = security_crew.kickoff()
                security_audit = str(security_result)
                print(f"\nSecurity Audit Result:\n{security_audit}\n")
            if not Config.ENABLE_AUTO_PR:
                print("Auto-PR is disabled. Skipping PR creation.")
                return {
                    "issue_id": issue_id,
                    "issue_type": issue_type,
                    "analysis": analysis,
                    "fix": fix_code,
                    "security_audit": security_audit,
                    "pr_created": False,
                }
            print("Step 4: Creating Pull Request...")
            pr_task = create_pr_task(self.pr_agent, fix_code, security_audit, issue_data)
            pr_crew = Crew(
                agents=[self.pr_agent],
                tasks=[pr_task],
                process=Process.sequential,
                verbose=True,
            )
            pr_result = pr_crew.kickoff()
            pr_description = str(pr_result)
            pr_title = f"Fix: {issue_type} #{issue_id}"
            if "title:" in pr_description.lower():
                lines = pr_description.split("\n")
                for line in lines:
                    if "title:" in line.lower():
                        pr_title = line.split(":", 1)[1].strip()
                        break
            branch_name = f"auto-fix/{issue_type}-{issue_id}-{int(time.time())}"
            if self.github.create_branch(branch_name):
                self._apply_fix(fix_code, branch_name, issue_data)
                pr = self.github.create_pull_request(
                    title=pr_title,
                    body=pr_description,
                    head=branch_name,
                    base="main"
                )
                if pr:
                    print(f"\n✅ Pull Request created: {pr['html_url']}")
                    self.processed_issues.add(issue_key)
                    return {
                        "issue_id": issue_id,
                        "issue_type": issue_type,
                        "analysis": analysis,
                        "fix": fix_code,
                        "security_audit": security_audit,
                        "pr_created": True,
                        "pr_url": pr["html_url"],
                        "pr_number": pr["number"],
                    }
                else:
                    print("❌ Failed to create Pull Request")
                    return None
            else:
                print("❌ Failed to create branch")
                return None
        except Exception as e:
            print(f"❌ Error processing issue: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _apply_fix(self, fix_code: str, branch_name: str, issue_data: Dict[str, Any]):
        fix_file_path = f"fixes/auto-fix-{issue_data.get('id')}.md"
        fix_content = f"""# Auto-Generated Fix

## Issue
Type: {issue_data.get('type')}
ID: {issue_data.get('id')}

## Fix Code
{fix_code}

## Generated at
{datetime.now().isoformat()}
"""
        self.github.create_or_update_file(
            path=fix_file_path,
            content=fix_content,
            message=f"Auto-fix for {issue_data.get('type')} #{issue_data.get('id')}",
            branch=branch_name
        )
    
    def run_monitoring_cycle(self):
        print(f"\n{'='*60}")
        print(f"Monitoring Cycle - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")
        github_data = self.collect_github_data()
        monitor_task = create_monitor_task(self.monitor_agent, github_data)
        monitor_crew = Crew(
            agents=[self.monitor_agent],
            tasks=[monitor_task],
            process=Process.sequential,
            verbose=True,
        )
        monitor_result = monitor_crew.kickoff()
        print(f"\nMonitor Result:\n{monitor_result}\n")
        issues_to_process = self._parse_monitor_result(
            monitor_result, github_data
        )
        results = []
        for issue_data in issues_to_process:
            result = self.process_issue(issue_data)
            if result:
                results.append(result)
        return results
    
    def _parse_monitor_result(
        self, monitor_result: str, github_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        issues = []
        try:
            import re
            json_array_match = re.search(r'\[.*?\]', monitor_result, re.DOTALL)
            if json_array_match:
                try:
                    parsed = json.loads(json_array_match.group())
                    if isinstance(parsed, list):
                        for item in parsed:
                            if isinstance(item, dict) and item.get("needs_fix", False):
                                issue_id = item.get("id")
                                issue_type = item.get("type")
                                if issue_type == "build_failure":
                                    workflow = next(
                                        (w for w in github_data["failed_workflows"] 
                                         if w["id"] == issue_id),
                                        None
                                    )
                                    if workflow:
                                        issues.append({
                                            "type": "build_failure",
                                            "id": issue_id,
                                            "logs": workflow.get("logs", ""),
                                            "workflow_name": workflow.get("name", ""),
                                        })
                                elif issue_type == "bug_report":
                                    issue = next(
                                        (i for i in github_data["open_issues"]
                                         if i["number"] == issue_id),
                                        None
                                    )
                                    if issue:
                                        issues.append({
                                            "type": "bug_report",
                                            "id": issue_id,
                                            "issue_body": issue.get("body", ""),
                                            "issue_title": issue.get("title", ""),
                                        })
                except json.JSONDecodeError:
                    pass
            if not issues:
                json_obj_match = re.search(r'\{[^{}]*"needs_fix"[^{}]*\}', monitor_result, re.DOTALL)
                if json_obj_match:
                    try:
                        item = json.loads(json_obj_match.group())
                        if isinstance(item, dict) and item.get("needs_fix", False):
                            issue_id = item.get("id")
                            issue_type = item.get("type")
                            if issue_type == "build_failure":
                                workflow = next(
                                    (w for w in github_data["failed_workflows"] 
                                     if w["id"] == issue_id),
                                    None
                                )
                                if workflow:
                                    issues.append({
                                        "type": "build_failure",
                                        "id": issue_id,
                                        "logs": workflow.get("logs", ""),
                                        "workflow_name": workflow.get("name", ""),
                                    })
                            elif issue_type == "bug_report":
                                issue = next(
                                    (i for i in github_data["open_issues"]
                                     if i["number"] == issue_id),
                                    None
                                )
                                if issue:
                                    issues.append({
                                        "type": "bug_report",
                                        "id": issue_id,
                                        "issue_body": issue.get("body", ""),
                                        "issue_title": issue.get("title", ""),
                                    })
                    except json.JSONDecodeError:
                        pass
        except Exception as e:
            print(f"Error parsing monitor result: {e}")
        if not issues:
            print("Using fallback: processing first available issues...")
            if github_data.get("failed_workflows"):
                workflow = github_data["failed_workflows"][0]
                issues.append({
                    "type": "build_failure",
                    "id": workflow["id"],
                    "logs": workflow.get("logs", ""),
                    "workflow_name": workflow.get("name", ""),
                })
            if github_data.get("open_issues"):
                issue = github_data["open_issues"][0]
                issues.append({
                    "type": "bug_report",
                    "id": issue["number"],
                    "issue_body": issue.get("body", ""),
                    "issue_title": issue.get("title", ""),
                })
        return issues
    
    def run_continuous(self):
        print("Starting Self-Healing CI/CD System...")
        print(f"Monitoring interval: {Config.MONITOR_INTERVAL} seconds")
        print(f"Repository: {Config.get_repo_full_name()}\n")
        try:
            while True:
                self.run_monitoring_cycle()
                print(f"\nWaiting {Config.MONITOR_INTERVAL} seconds until next cycle...\n")
                time.sleep(Config.MONITOR_INTERVAL)
        except KeyboardInterrupt:
            print("\n\nShutting down Self-Healing CI/CD System...")
    
    def run_once(self):
        return self.run_monitoring_cycle()


def main():
    import sys
    system = SelfHealingSystem()
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        system.run_once()
    else:
        system.run_continuous()


if __name__ == "__main__":
    main()

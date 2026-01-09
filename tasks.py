from crewai import Task
from typing import Dict, Any


def create_monitor_task(monitor_agent, github_data: Dict[str, Any]) -> Task:
    failed_workflows = github_data.get("failed_workflows", [])
    open_issues = github_data.get("open_issues", [])
    context = f"""
    Failed Workflows: {len(failed_workflows)} found
    Open Issues: {len(open_issues)} found
    
    Analyze these and identify which ones need immediate attention.
    Prioritize based on:
    1. Build failures blocking development
    2. Critical bugs affecting production
    3. Security-related issues
    
    Return a JSON structure with:
    - priority: "high", "medium", or "low"
    - type: "build_failure" or "bug_report"
    - id: workflow_id or issue_number
    - summary: brief description
    - needs_fix: true/false
    """
    return Task(
        description=f"""
        Monitor the GitHub repository and identify issues that need fixing.
        
        {context}
        
        Review the failed workflows and open issues. Determine which ones 
        require automated fixes and prioritize them.
        """,
        agent=monitor_agent,
        expected_output="A JSON object with prioritized issues that need fixing, including priority level, type, ID, summary, and whether a fix is needed."
    )


def create_analyzer_task(analyzer_agent, issue_data: Dict[str, Any]) -> Task:
    issue_type = issue_data.get("type")
    issue_id = issue_data.get("id")
    logs = issue_data.get("logs", "")
    issue_body = issue_data.get("issue_body", "")
    if issue_type == "build_failure":
        context = f"""
        Workflow ID: {issue_id}
        Logs: {logs}
        
        Analyze the build failure logs to identify:
        1. The root cause of the failure
        2. Which files are affected
        3. What specific error occurred
        4. The fix approach needed
        """
    else:
        context = f"""
        Issue #{issue_id}
        Description: {issue_body}
        
        Analyze the bug report to understand:
        1. What the expected behavior should be
        2. What the actual behavior is
        3. Which files/components are likely affected
        4. The root cause of the bug
        5. The fix approach needed
        """
    return Task(
        description=f"""
        Analyze the issue and determine the root cause and fix approach.
        
        {context}
        
        Provide a detailed analysis including:
        - Root cause identification
        - Affected files and components
        - Specific fix requirements
        - Code changes needed
        """,
        agent=analyzer_agent,
        expected_output="A detailed analysis report with root cause, affected files, and specific fix requirements."
    )


def create_fixer_task(fixer_agent, analysis: str, issue_data: Dict[str, Any]) -> Task:
    issue_type = issue_data.get("type")
    affected_files = issue_data.get("affected_files", [])
    return Task(
        description=f"""
        Based on the analysis, write the code fix.
        
        Analysis: {analysis}
        Issue Type: {issue_type}
        Affected Files: {affected_files}
        
        Write the complete fix including:
        1. All necessary code changes
        2. Updated file contents
        3. Any new files that need to be created
        4. Test updates if needed
        
        Ensure the fix:
        - Addresses the root cause
        - Follows best practices
        - Is well-documented
        - Doesn't break existing functionality
        """,
        agent=fixer_agent,
        expected_output="Complete code fix with all file changes, including full file contents for modified files."
    )


def create_security_task(security_agent, fix_code: str, issue_data: Dict[str, Any]) -> Task:
    return Task(
        description=f"""
        Review the proposed fix for security vulnerabilities.
        
        Fix Code: {fix_code}
        Issue Type: {issue_data.get('type')}
        
        Perform a comprehensive security audit:
        1. Check for common vulnerabilities (SQL injection, XSS, etc.)
        2. Verify authentication/authorization is handled correctly
        3. Check for sensitive data exposure
        4. Verify input validation
        5. Check for insecure dependencies or APIs
        
        If security issues are found, provide recommendations.
        If the code is secure, approve it.
        """,
        agent=security_agent,
        expected_output="Security audit report with approval status and any security recommendations."
    )


def create_pr_task(pr_agent, fix_summary: str, security_audit: str, issue_data: Dict[str, Any]) -> Task:
    return Task(
        description=f"""
        Create a Pull Request for the fix.
        
        Fix Summary: {fix_summary}
        Security Audit: {security_audit}
        Issue: {issue_data.get('type')} #{issue_data.get('id')}
        
        Create a comprehensive PR description including:
        1. Clear title describing the fix
        2. Description of the problem
        3. Explanation of the solution
        4. Security audit results
        5. Testing recommendations
        6. Related issue/workflow references
        
        Ensure the PR follows best practices and is ready for review.
        """,
        agent=pr_agent,
        expected_output="Complete PR description with title, body, and metadata ready for GitHub."
    )

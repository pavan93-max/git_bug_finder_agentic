from github import Github
from typing import List, Dict, Optional
from datetime import datetime
from config import Config


class GitHubIntegration:
    def __init__(self):
        try:
            self.github = Github(Config.GITHUB_TOKEN)
            self.repo = self.github.get_repo(Config.get_repo_full_name())
        except Exception as e:
            raise ValueError(f"Failed to initialize GitHub client: {e}. Check your GITHUB_TOKEN and repository name.")
    
    def get_failed_workflows(self, limit: int = 10) -> List[Dict]:
        workflows = []
        try:
            runs = self.repo.get_workflow_runs()
            count = 0
            for run in runs:
                if count >= limit:
                    break
                if run.conclusion == "failure":
                    workflows.append({
                        "id": run.id,
                        "name": run.name,
                        "head_branch": run.head_branch,
                        "created_at": run.created_at.isoformat(),
                        "conclusion": run.conclusion,
                        "html_url": run.html_url,
                        "run_number": run.run_number,
                    })
                    count += 1
        except Exception as e:
            print(f"Error fetching failed workflows: {e}")
        return workflows
    
    def get_workflow_logs(self, run_id: int) -> str:
        try:
            run = self.repo.get_workflow_run(run_id)
            return f"Workflow run {run_id} logs - URL: {run.html_url}"
        except Exception as e:
            return f"Error fetching logs: {str(e)}"
    
    def get_open_issues(self, label: Optional[str] = None) -> List[Dict]:
        issues = []
        try:
            labels_list = [label] if label else None
            for issue in self.repo.get_issues(state="open", labels=labels_list):
                if issue.pull_request:
                    continue
                issues.append({
                    "number": issue.number,
                    "title": issue.title,
                    "body": issue.body or "",
                    "labels": [l.name for l in issue.labels],
                    "created_at": issue.created_at.isoformat(),
                    "html_url": issue.html_url,
                    "user": issue.user.login,
                })
        except Exception as e:
            print(f"Error fetching open issues: {e}")
        return issues
    
    def get_issue_comments(self, issue_number: int) -> List[Dict]:
        try:
            issue = self.repo.get_issue(issue_number)
            comments = []
            for comment in issue.get_comments():
                comments.append({
                    "id": comment.id,
                    "body": comment.body or "",
                    "user": comment.user.login,
                    "created_at": comment.created_at.isoformat(),
                })
            return comments
        except Exception as e:
            print(f"Error fetching issue comments: {e}")
            return []
    
    def create_branch(self, branch_name: str, base_branch: str = "main") -> bool:
        try:
            base_ref = self.repo.get_git_ref(f"heads/{base_branch}")
            self.repo.create_git_ref(
                ref=f"refs/heads/{branch_name}",
                sha=base_ref.object.sha
            )
            return True
        except Exception as e:
            print(f"Error creating branch: {e}")
            return False
    
    def create_or_update_file(
        self,
        path: str,
        content: str,
        message: str,
        branch: str,
        sha: Optional[str] = None
    ) -> bool:
        try:
            if sha:
                self.repo.update_file(
                    path=path,
                    message=message,
                    content=content,
                    sha=sha,
                    branch=branch
                )
            else:
                self.repo.create_file(
                    path=path,
                    message=message,
                    content=content,
                    branch=branch
                )
            return True
        except Exception as e:
            print(f"Error creating/updating file: {e}")
            return False
    
    def create_pull_request(
        self,
        title: str,
        body: str,
        head: str,
        base: str = "main"
    ) -> Optional[Dict]:
        try:
            pr = self.repo.create_pull(
                title=title,
                body=body,
                head=head,
                base=base
            )
            return {
                "number": pr.number,
                "title": pr.title,
                "html_url": pr.html_url,
                "state": pr.state,
            }
        except Exception as e:
            print(f"Error creating PR: {e}")
            return None
    
    def get_file_content(self, path: str, ref: str = "main") -> Optional[str]:
        try:
            file = self.repo.get_contents(path, ref=ref)
            if file.encoding == "base64":
                import base64
                return base64.b64decode(file.content).decode("utf-8")
            return file.content
        except Exception as e:
            print(f"Error getting file content: {e}")
            return None
    
    def get_file_sha(self, path: str, ref: str = "main") -> Optional[str]:
        try:
            file = self.repo.get_contents(path, ref=ref)
            return file.sha
        except Exception as e:
            print(f"Error getting file SHA: {e}")
            return None


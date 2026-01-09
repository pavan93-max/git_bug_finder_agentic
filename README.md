# Self-Healing Multi-Agent CI/CD System

An intelligent, autonomous CI/CD system powered by CrewAI that automatically monitors GitHub repositories, analyzes build failures and bug reports, generates code fixes, performs security audits, and creates Pull Requests.

## 🎯 Overview

This system uses a team of specialized AI agents working together to maintain and heal your CI/CD pipeline. When a build fails or a bug is reported, the system automatically:

1. **Monitors** your repository for issues
2. **Analyzes** logs and error messages to identify root causes
3. **Generates** code fixes based on the analysis
4. **Audits** the fixes for security vulnerabilities
5. **Creates** Pull Requests with detailed descriptions

## 🏗️ Architecture

The system consists of five specialized AI agents:

| Agent | Role | Responsibility |
|-------|------|----------------|
| **Monitor Agent** | CI/CD Monitor | Watches GitHub for build failures and bug reports |
| **Analyzer Agent** | Log Analysis Specialist | Analyzes logs and identifies root causes |
| **Fixer Agent** | Code Fix Specialist | Writes code fixes based on analysis |
| **Security Agent** | Security Auditor | Audits code for security vulnerabilities |
| **PR Agent** | Pull Request Manager | Creates well-documented Pull Requests |

## ✨ Features

- **Automated Monitoring**: Continuously monitors GitHub repositories for build failures and bug reports
- **Intelligent Analysis**: AI-powered log analysis to identify root causes
- **Auto-Fix Generation**: Automatically generates code fixes based on analysis
- **Security Auditing**: Comprehensive security review before PR creation
- **Pull Request Management**: Creates well-documented PRs with detailed descriptions
- **Duplicate Prevention**: Tracks processed issues to avoid duplicate processing
- **Configurable**: Enable/disable features via environment variables

## 📋 Prerequisites

- Python 3.8 or higher
- GitHub Personal Access Token with the following permissions:
  - `repo` (full control of private repositories)
  - `workflow` (update GitHub Action workflows)
  - `issues` (read and write access to issues)
- OpenAI API key (or compatible LLM provider)

## 🚀 Quick Start

### 1. Installation

```bash
git clone <your-repo-url>
cd project
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
GITHUB_TOKEN=your_github_personal_access_token_here
GITHUB_REPO_OWNER=your_username
GITHUB_REPO_NAME=your_repo_name

MONITOR_INTERVAL=60
ENABLE_AUTO_FIX=true
ENABLE_SECURITY_AUDIT=true
ENABLE_AUTO_PR=true
LLM_MODEL=gpt-4
TEMPERATURE=0.7
```

Or use the interactive setup script:

```bash
python setup.py
```

### 3. Run the System

**Continuous monitoring:**
```bash
python self_healing_system.py
```

**Single run:**
```bash
python self_healing_system.py --once
```

## 📁 Project Structure

```
project/
├── agents/                  # AI Agent definitions
│   ├── __init__.py
│   ├── monitor_agent.py    # Monitors GitHub for issues
│   ├── analyzer_agent.py   # Analyzes logs and failures
│   ├── fixer_agent.py      # Writes code fixes
│   ├── security_agent.py   # Audits code security
│   └── pr_agent.py         # Manages Pull Requests
├── config.py               # Configuration management
├── github_integration.py   # GitHub API wrapper
├── tasks.py                # Task definitions for agents
├── self_healing_system.py  # Main orchestration system
├── setup.py                # Interactive setup script
├── example_usage.py        # Usage examples
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🔄 How It Works

### Workflow

1. **Monitoring Phase**
   - Monitor Agent checks GitHub for failed workflow runs and open issues
   - Issues are prioritized based on severity and impact

2. **Analysis Phase**
   - Analyzer Agent examines logs, error messages, and issue descriptions
   - Identifies root causes and affected files/components

3. **Fix Generation Phase**
   - Fixer Agent generates code fixes based on the analysis
   - Ensures fixes follow best practices and don't break existing functionality

4. **Security Audit Phase**
   - Security Agent reviews the fix for vulnerabilities
   - Checks for common security issues (SQL injection, XSS, etc.)
   - Provides security recommendations

5. **PR Creation Phase**
   - PR Agent creates a new branch
   - Applies the fix to the repository
   - Creates a Pull Request with detailed description

### Example Flow

```
Build Failure Detected
    ↓
Monitor Agent identifies priority
    ↓
Analyzer Agent finds root cause: "Missing import statement"
    ↓
Fixer Agent generates fix: "Add import statement"
    ↓
Security Agent approves fix (no security issues)
    ↓
PR Agent creates PR: "Fix: Add missing import statement"
    ↓
Pull Request Created ✅
```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENAI_API_KEY` | OpenAI API key | - | Yes |
| `GITHUB_TOKEN` | GitHub Personal Access Token | - | Yes |
| `GITHUB_REPO_OWNER` | Repository owner (username/org) | - | Yes |
| `GITHUB_REPO_NAME` | Repository name | - | Yes |
| `MONITOR_INTERVAL` | Seconds between monitoring cycles | 60 | No |
| `ENABLE_AUTO_FIX` | Enable automatic fix generation | true | No |
| `ENABLE_SECURITY_AUDIT` | Enable security auditing | true | No |
| `ENABLE_AUTO_PR` | Enable automatic PR creation | true | No |
| `LLM_MODEL` | LLM model to use | gpt-4 | No |
| `TEMPERATURE` | LLM temperature setting | 0.7 | No |

### Programmatic Configuration

You can also configure the system programmatically:

```python
from self_healing_system import SelfHealingSystem
from config import Config

Config.MONITOR_INTERVAL = 120
Config.ENABLE_AUTO_FIX = True
Config.ENABLE_SECURITY_AUDIT = True
Config.ENABLE_AUTO_PR = False

system = SelfHealingSystem()
system.run_once()
```

## 📖 Usage Examples

### Basic Usage

```python
from self_healing_system import SelfHealingSystem

system = SelfHealingSystem()
system.run_continuous()
```

### Single Run

```python
from self_healing_system import SelfHealingSystem

system = SelfHealingSystem()
results = system.run_once()

for result in results:
    print(f"Issue {result['issue_id']} processed")
    if result['pr_created']:
        print(f"PR created: {result['pr_url']}")
```

### Custom Configuration

```python
from self_healing_system import SelfHealingSystem
from config import Config

Config.MONITOR_INTERVAL = 300
Config.ENABLE_AUTO_PR = False

system = SelfHealingSystem()
system.run_once()
```

## 🛡️ Security Considerations

- **GitHub Token**: Store your GitHub token securely and never commit it to version control
- **API Keys**: Keep your OpenAI API key secure
- **Permissions**: Use the minimum required permissions for your GitHub token
- **Code Review**: Always review auto-generated PRs before merging
- **Testing**: The system creates PRs but doesn't auto-merge them

## 🐛 Troubleshooting

### Configuration Validation Failed

**Problem**: System fails to start with configuration error.

**Solution**:
- Ensure all required environment variables are set in your `.env` file
- Check that your GitHub token has the correct permissions
- Verify repository name and owner are correct

### GitHub API Errors

**Problem**: Errors when accessing GitHub API.

**Solution**:
- Verify your GitHub token is valid and not expired
- Check that the repository name and owner are correct
- Ensure the token has access to the repository
- Check GitHub API rate limits

### LLM Errors

**Problem**: Errors when calling OpenAI API.

**Solution**:
- Verify your OpenAI API key is valid
- Check your API quota and billing
- Ensure the model name is correct (e.g., `gpt-4`, `gpt-3.5-turbo`)
- Check network connectivity

### No Issues Processed

**Problem**: System runs but doesn't process any issues.

**Solution**:
- Check if there are actually failed workflows or open issues
- Verify the Monitor Agent is correctly identifying issues
- Check the console output for parsing errors
- Review the monitor result output

## 📝 Notes

- The system tracks processed issues to avoid duplicate processing
- PRs are created but not automatically merged (requires manual review)
- The fix application logic is simplified and may need customization for your codebase
- Log parsing from GitHub workflows may require additional API calls in production
- The system uses CrewAI for agent orchestration and OpenAI for LLM capabilities

## 🔧 Development

### Running Tests

```bash
python -m pytest tests/
```

### Code Quality

```bash
flake8 .
black .
mypy .
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Built with [CrewAI](https://github.com/joaomdmoura/crewAI) - Multi-agent AI framework
- Uses [PyGithub](https://github.com/PyGithub/PyGithub) - GitHub API integration
- Powered by OpenAI's language models

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Note**: This system is designed to assist with CI/CD maintenance but should not replace human code review. Always review auto-generated PRs before merging.

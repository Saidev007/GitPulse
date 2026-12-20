# ⚡ GitPulse

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Stars](https://img.shields.io/github/stars/Saidev007/GitPulse?style=social)

A lightweight Python CLI for testing Git commit dates, exploring commit history and automating scheduled test commits.

## 🚀 Features

- Specific date selection
- Today's commits
- Custom date ranges
- Weekday selection
- Automatic daily scheduling
- Duplicate daily entry prevention
- No external Python dependencies

## 📥 Download

[Download GitPulse ZIP](https://github.com/Saidev007/GitPulse/archive/refs/heads/main.zip)

Extract the ZIP and open a terminal inside the extracted folder.

Alternatively, clone using Git:

```powershell
git clone https://github.com/Saidev007/GitPulse.git
cd GitPulse
```

## 📋 Requirements

- [Python 3.10+](https://www.python.org/downloads/)
- [Git](https://git-scm.com/downloads)
- GitHub account
- Windows for automatic scheduling

## ⚙️ Setup

Create a separate test repository on GitHub with README enabled and `main` as its default branch.

Replace YOUR_USERNAME with your GitHub username.

```powershell
git clone https://github.com/YOUR_USERNAME/test-repo.git ../test-repo
```

Configure GitPulse:

```powershell
python gitpulse.py --setup "../test-repo"
```

Ensure Git authentication and your Git username and email are configured.

## ▶️ Usage

Launch GitPulse:

```powershell
python gitpulse.py
```

### Available Options

| Option | Function |
|--------|----------|
| 1 | Specific date |
| 2 | Today |
| 3 | Custom date range and weekdays |
| 4 | Enable automatic daily tests |
| 5 | Disable automatic daily tests |
| 0 | Exit |

### Example

Select option `1` and enter:

- Date: `2025-06-15`
- Number of test commits: `1`
- Confirmation: `PUSH`

Dates use the YYYY-MM-DD format.

## 🤖 Automatic Scheduling

Option 4 registers a Windows scheduled task.

- Runs at 8 PM local time
- Starts the following day
- Requires a signed-in Windows session
- Generates one labelled daily test commit
- Can be disabled using option 5

Windows task registration is experimental and requires further testing.

## 🧪 Running Tests

```powershell
python -m unittest -v
```

The included tests use temporary local repositories without accessing GitHub.

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| Python not recognized | Install Python and enable PATH |
| Git not recognized | Install Git |
| Authentication failed | Sign in to GitHub through Git Credential Manager |
| Dirty working tree | Review pending changes using git status |
| Repository mismatch | Verify your configured repository and origin |

## ⚠️ Responsible Usage

GitPulse is designed for educational purposes, Git history testing and dashboard development.

Generated commits are explicitly labelled as test activity. Do not use them to misrepresent genuine development experience.

Use only repositories you own or have permission to modify.

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository.
2. Create a feature branch.
3. Make and test your changes.
4. Submit a pull request.

## 📄 License

Distributed under the [MIT License](LICENSE).

## 👨‍💻 Author

**Sai Sharan Kn**

[GitHub](https://github.com/Saidev007)

---

⭐ If you find GitPulse useful, consider starring the repository!

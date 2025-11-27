# GitHub Setup Guide

Follow these steps to create a GitHub repository and push your code.

## Step 1: Create GitHub Repository

1. Go to [GitHub](https://github.com/new)
2. Repository name: `ceval` (or your preferred name)
3. Description: `Continuous Evaluation Platform for LLMs`
4. Choose: **Public** or **Private**
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click **Create repository**

## Step 2: Push Code to GitHub

After creating the repository, run these commands:

```bash
cd e:/DocOps

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/ceval.git

# Push code
git branch -M main
git push -u origin main
```

## Step 3: Configure Repository Settings (Optional)

### Add Topics
Go to repository → About → Settings → Add topics:
- `llm`
- `evaluation`
- `ai`
- `monitoring`
- `python`
- `fastapi`

### Add Description
"Continuous Evaluation Platform for LLMs - Monitor hallucination, toxicity, compliance, and more in production"

### Enable GitHub Pages (for docs)
Settings → Pages → Source: `main` branch → `/docs` folder

## Alternative: Using GitHub CLI

If you have GitHub CLI installed:

```bash
cd e:/DocOps

# Create repo and push (replace YOUR_USERNAME)
gh repo create YOUR_USERNAME/ceval --public --source=. --remote=origin --push

# Or for private repo
gh repo create YOUR_USERNAME/ceval --private --source=. --remote=origin --push
```

## Verify

After pushing, your repository should contain:
- `backend/` - Python backend code
- `docs/` - Documentation
- `README.md` - Main documentation
- `LICENSE` - MIT license
- `CONTRIBUTING.md` - Contribution guidelines
- `CHANGELOG.md` - Version history

## Next Steps

1. Add repository badges to README
2. Set up GitHub Actions for CI/CD
3. Configure branch protection rules
4. Add collaborators (if team project)

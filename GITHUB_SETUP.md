# GitHub Setup Checklist

Before pushing this repository to GitHub, follow these steps to ensure security and proper configuration.

## Pre-Push Security Checklist

### 1. Verify Sensitive Files Are Excluded
```bash
# Check that .env is not tracked
git status

# Should NOT see:
# - .env
# - output_data/
# - *.csv
# - __pycache__/
```

### 2. Remove Any Committed Sensitive Data
If .env was previously committed:
```bash
# Remove from git history (IMPORTANT!)
git rm --cached .env
git commit -m "Remove .env from tracking"

# For complete history cleanup (if needed):
# git filter-branch --force --index-filter \
#   "git rm --cached --ignore-unmatch .env" \
#   --prune-empty --tag-name-filter cat -- --all
```

### 3. Verify .gitignore Is Working
```bash
# Test gitignore
echo "test" > .env
git status  # Should NOT show .env as untracked

# Clean up test
rm .env
```

### 4. Create .env Locally (Don't Commit!)
```bash
# Copy template
cp .env.example .env

# Edit with your actual credentials
nano .env  # or use your preferred editor
```

## Initial Git Setup

### 1. Initialize Repository (if not done)
```bash
git init
git add .
git commit -m "Initial commit: Optimized forecasting system"
```

### 2. Create GitHub Repository
1. Go to https://github.com/new
2. Repository name: `predis-backend` (or your choice)
3. Description: "Optimized time-series forecasting system with Sktime"
4. Visibility: **Private** (recommended for business code)
5. **DO NOT** initialize with README (we already have one)

### 3. Link and Push
```bash
# Add remote
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Post-Push Configuration

### 1. Enable GitHub Security Features

#### A. Enable Dependabot
- Go to repository Settings > Security > Dependabot
- Enable "Dependabot alerts"
- Enable "Dependabot security updates"

#### B. Add Branch Protection Rules
- Settings > Branches > Add rule
- Branch name pattern: `main`
- Enable:
  - [ ] Require pull request reviews before merging
  - [ ] Require status checks to pass
  - [ ] Include administrators

#### C. Configure Secrets (for CI/CD if needed)
- Settings > Secrets and variables > Actions
- Add secrets:
  - `DB_USER`
  - `DB_PASSWORD`
  - `DB_HOST`
  - `DB_PORT`
  - `DB_NAME`

### 2. Add Collaborators
- Settings > Collaborators
- Add team members with appropriate permissions

### 3. Set Up GitHub Actions (Optional)
Create `.github/workflows/test.yml` for automated testing:

```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      - run: pip install -r requirements.txt
      - run: python -m pytest  # if you add tests
```

## Ongoing Maintenance

### Regular Tasks
1. **Weekly**: Review Dependabot alerts
2. **Monthly**: Update dependencies
3. **Quarterly**: Security audit
4. **Before releases**: Full testing

### Update Dependencies
```bash
# Check for outdated packages
pip list --outdated

# Update requirements.txt
pip freeze > requirements.txt

# Commit updates
git add requirements.txt
git commit -m "Update dependencies"
git push
```

## Team Onboarding

### For New Team Members
1. Clone repository
   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
   cd YOUR_REPO
   ```

2. Set up environment
   ```bash
   # Copy environment template
   cp .env.example .env
   
   # Get credentials from team lead
   # Edit .env with actual values
   nano .env
   ```

3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

4. Verify setup
   ```bash
   python3 main.py
   ```

## Security Reminders

### ⚠️ NEVER Commit:
- `.env` file
- Database credentials
- API keys
- CSV output files with business data
- `__pycache__` or other generated files

### ✅ ALWAYS:
- Use `.env.example` as template
- Keep `.gitignore` up to date
- Review code before pushing
- Use pull requests for changes
- Keep dependencies updated

## Emergency Procedures

### If Credentials Are Leaked
1. **Immediately** rotate all affected credentials
2. Remove from git history (see step 2 above)
3. Force push cleaned history
4. Notify team
5. Review access logs

### If Repository Made Public Accidentally
1. Make repository private immediately
2. Rotate all credentials
3. Review commit history for sensitive data
4. Clean history if needed

## Support

For questions or issues:
- Check README.md for usage documentation
- Check SECURITY.md for security guidelines
- Contact development team

---

## Quick Reference Commands

```bash
# Check git status (should not show .env)
git status

# Add all changes
git add .

# Commit changes
git commit -m "Your commit message"

# Push to GitHub
git push origin main

# Pull latest changes
git pull origin main

# Create new branch
git checkout -b feature-name

# Switch branches
git checkout main

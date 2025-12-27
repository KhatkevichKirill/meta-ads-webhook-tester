# GitHub Publishing Instructions

## Preparation for Publishing

All files are already prepared. You just need to initialize git and push to the repository.

## Publishing Steps

### 1. Initialize Git Repository

```bash
cd "meta webhook"
git init
git branch -M main  # Use main instead of master
```

### 2. Add Files

```bash
# Add all files (venv will be automatically excluded via .gitignore)
git add .
```

### 3. Verify What's Added

```bash
# Check that venv/ and other sensitive files are not added
git status
```

Make sure these are NOT added:
- `venv/`
- `config.py` (if created)
- `.env` files
- `*.pyc` files

### 4. First Commit

```bash
git commit -m "Initial commit: Facebook Marketing API Webhook Sender"
```

### 5. Create GitHub Repository

1. Go to https://github.com/new
2. Create a new repository (e.g., `facebook-webhook-sender` or `meta-ads-webhook-tester`)
3. **DO NOT** initialize with README, .gitignore, or license (they already exist)
4. Copy the repository URL

### 6. Link Remote Repository

```bash
# Replace <your-username> and <repo-name> with your values
git remote add origin https://github.com/<your-username>/<repo-name>.git

# Or via SSH
git remote add origin git@github.com:<your-username>/<repo-name>.git
```

### 7. Push to GitHub

```bash
git push -u origin main
```

### 8. Repository Setup (Optional)

After publishing, you can:
- Add repository description
- Add topics (e.g., `n8n`, `facebook`, `webhook`, `testing`, `automation`)
- Set up GitHub Pages (if needed)
- Add Issues and Pull Request templates

## Important Reminders

✅ **Make sure:**
- All real URLs are replaced with placeholders
- All real tokens are replaced with placeholders
- `.gitignore` is correctly configured
- `venv/` won't be included in the repository

❌ **DO NOT commit:**
- `config.py` with real data
- `.env` files
- Virtual environment
- Local IDE settings

## Updating Repository in the Future

```bash
git add .
git commit -m "Description of changes"
git push
```

## Useful Commands

```bash
# Check what will be committed
git status

# View changes
git diff

# Unstage a file (but don't delete locally)
git reset HEAD <file>

# View commit history
git log --oneline
```

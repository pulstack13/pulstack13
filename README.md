# GitHub contribution snake

This repository contains a GitHub Actions workflow that generates the animated snake from the repository owner's contribution graph and publishes the SVGs to an `output` branch.

## Add it to your profile

1. Put these files in a public repository named exactly after your GitHub username (your profile README repository).
2. In **Settings → Actions → General → Workflow permissions**, allow **Read and write permissions**.
3. Run **Actions → Generate contribution snake → Run workflow** once. The workflow also refreshes daily.
4. Add this to your profile `README.md`, replacing `YOUR_USERNAME` with your GitHub username:

```md
![Contribution Snake](https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_USERNAME/output/github-contribution-grid-snake.svg)
```

For dark mode, use both images:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_USERNAME/output/github-contribution-grid-snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_USERNAME/output/github-contribution-grid-snake.svg">
  <img alt="GitHub contribution graph snake animation" src="https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_USERNAME/output/github-contribution-grid-snake.svg">
</picture>
```

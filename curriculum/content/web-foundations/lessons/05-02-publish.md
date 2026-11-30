---
title: Publish
module: 5
position: 2
minutes: 30
objectives:
  - Publish a static website with GitHub Pages
  - Explain the difference between a user site and a project site, and why relative paths matter
  - Update the published site and check it online
skills: [web-publishing, git-github-basics]
sources:
  - title: "GitHub Docs: Quickstart for GitHub Pages"
    url: https://docs.github.com/en/pages/quickstart
  - title: "GitHub Docs: Configuring a publishing source for your GitHub Pages site"
    url: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
  - title: "GitHub Docs: Adding a file to a repository"
    url: https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository
---

## Why this matters

A website on your laptop helps nobody. Publishing it gives you a real address you can put on your CV, send to employers and open on your phone. Your portfolio is a **static site**: just HTML, CSS, JavaScript and images, with no server code or database. Static sites can be hosted for free, and **GitHub Pages** is one of the simplest ways.

## What you need

- A free **GitHub** account (github.com).
- Your site in one folder, with the home page named **`index.html`** at the top level of that folder. Web servers show `index.html` when someone visits the folder's address.

```text
portfolio/
  index.html
  style.css
  script.js
  images/
    me.jpg
```

## User site or project site?

| Repository name | Address | Use for |
| --- | --- | --- |
| `your-username.github.io` | `https://your-username.github.io` | Your main personal site; one per account |
| Any other name, like `portfolio` | `https://your-username.github.io/portfolio/` | Each extra project |

For your portfolio, a **user site** gives the nicest address.

> [!WARNING]
> On a **project site**, the site lives in a sub-folder (`/portfolio/`). A root-relative link such as `href="/style.css"` would point to `your-username.github.io/style.css`, which doesn't exist. Use relative paths like `href="style.css"` and `src="images/me.jpg"` (lesson 2 of module 1), and your site works in any folder.

## Publishing: the browser method (no Git needed)

1. On GitHub, click **New repository**. Name it `your-username.github.io` (with your real username), make it **Public**, tick **Add a README** and click **Create repository**.
2. On the repository page, click **Add file → Upload files**, and drag in the **contents** of your site folder (`index.html`, `style.css`, `script.js` and the `images` folder), not the folder itself, so `index.html` ends up at the top level. Write a short message such as `Add portfolio site` and commit the changes. (Files uploaded in the browser can be up to 25 MiB each.)
3. Open **Settings → Pages**. Under **Build and deployment**, set **Source** to **Deploy from a branch**, choose the **main** branch and the **/ (root)** folder, and click **Save**.
4. Wait a minute or two (GitHub says changes can take up to 10 minutes), then visit `https://your-username.github.io`. The Pages settings page shows the address once the site is live.

GitHub Pages serves your site over **HTTPS** automatically.

## Publishing with Git

If you know Git (the Python course's last lesson and the Git course cover it), publish from your project folder:

```bash
git init
git add .
git commit -m "First version of my portfolio"
git branch -M main
git remote add origin https://github.com/your-username/your-username.github.io.git
git push -u origin main
```

Create the repository on GitHub **without** a README for this route, then turn on Pages in **Settings → Pages** as in step 3 above.

## Updating the site

- **Browser:** open a file on GitHub and click the pencil icon to edit it, or use **Add file → Upload files** again to replace files.
- **Git:** change files on your computer, then `git add .`, `git commit -m "…"` and `git push`.

Each change is published automatically within a few minutes. If you don't see it, do a hard refresh (**Ctrl + Shift + R**, or **Cmd + Shift + R** on a Mac) to skip the browser's cached copy.

## Check it online

Open the live address and check:

- every page, image, style and script loads: the **Network** panel shows no red `404` rows (case-sensitive file names are the usual culprit: `Me.JPG` is not `me.jpg`);
- the **Console** has no errors;
- it works on your **phone**;
- a **Lighthouse** report on the live site.

> [!TIP]
> Everything in a public repository is visible to everyone. Don't upload private documents, and never put passwords or API keys in your files.

## Other hosts and your own domain

Other free static hosts work the same way (upload or connect a GitHub repository): for example Netlify, Cloudflare Pages or Render's static sites. If you buy a domain such as `annapetrova.dev`, you can connect it in **Settings → Pages → Custom domain** and add the DNS records GitHub shows you (the DNS records from lesson 2 of module 1).

## Try it

Publish your portfolio with GitHub Pages. Then change one thing (for example, add a project) and publish the update. Open the live site on your phone and send the link to a friend.

## Summary

- A static site (HTML, CSS, JavaScript, images) can be hosted for free; `index.html` is the home page.
- `your-username.github.io` is your user site; other repositories become `/repository-name/` project sites.
- Use relative paths so the site works in any folder.
- Upload files in the browser or push with Git, then enable **Settings → Pages → Deploy from a branch**.
- Check the live site's Network panel, Console, phone view and Lighthouse report.

## Key terms

- **Static site:** A website made only of files sent to the browser as they are, with no server-side code.
- **Hosting:** A service that keeps your site on a server connected to the internet.
- **GitHub Pages:** GitHub's free hosting for static sites from a repository.
- **index.html:** The file a web server shows when a folder's address is visited.
- **Custom domain:** Your own domain name pointing to your hosted site.

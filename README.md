# Nizho — public website

`index.html` is the public landing page for Nizho. `privacy.html`, `updates.html`
and the pages in `docs/` go with it. There is no build step, and the pages load no
fonts, scripts or images from other sites. Screenshots live in `img/` and were
taken in a virtual machine. Open it directly
or host it anywhere static.

**One job:** explain Nizho to a first-time visitor, honestly. The copy is held
to the same bar as the rest of the project — *honesty over marketing*. It says
where each thing was tested (a virtual machine or a laptop, which build, which day)
and what has not been tried.

## Deploying (GitHub Pages)

Deployment is automated by [`.github/workflows/pages.yml`](.github/workflows/pages.yml),
which publishes this repository on every push to `main`. The site moved here from
the `website/` folder of [nizho-os/nizho](https://github.com/nizho-os/nizho), with its history.

**One-time setup** (repo owner, in the browser):

1. GitHub → repo **Settings → Pages**.
2. **Build and deployment → Source:** select **GitHub Actions**.

That's it. After the next push the site goes live at:

```
https://nizho-os.github.io/nizhoweb/
```

Re-run manually any time from the **Actions** tab → *Deploy website to GitHub
Pages* → *Run workflow*.

## Search engines

`robots.txt` has to sit at the root of the domain, and a project site on GitHub
Pages is served from `/nizhoweb/`, so this repository cannot provide one. Submit
`https://nizho-os.github.io/nizhoweb/sitemap.xml` in Google Search Console (and
Bing Webmaster Tools) once, and again if the page list changes.

## Links

- **Source code**, **Report a problem**, **Security**, **Licence** (footer) → the
  [nizho-os/nizho](https://github.com/nizho-os/nizho) repository.
- **Docs**, **Getting started**, **USB notes** → `docs/` on this site.
- **Build guide** → `docs/BUILDING.md` in nizho-os/nizho. There is no download yet:
  the installer has been used on one laptop and is not published.

## Design notes

- **Light theme by default**, dark on a toggle — the choice is
  remembered in `localStorage`; with no stored choice the page follows the OS.
- Accent is green: `#0e8a5f`, and `#3ad19a` on dark.
- The name: *Nizho* comes from the Tamil *nizhal* (நிழல்), shadow.
- Type: **Noto Serif** (headings), **Inter** (text), **JetBrains Mono** (commands), used
  if they are on the visitor's computer, with common system fonts as fallback.

---

## Repository discovery metadata

For GitHub repo settings — **Settings → General** (bio) and the **Topics**
control on the repo home. Kept accurate: no `go`, `d-bus`, or `flatpak` tags,
because those aren't what Nizho is built from.

### Bio (< 160 characters)

```
Immutable desktop Linux preview with atomic image updates and inspectable privacy settings. Not ready for everyday use; no download yet.
```

### Topics (20)

```
linux
immutable-os
bootc
composefs
privacy
desktop-linux
rust
kde-plasma
wayland
bubblewrap
sandboxing
immutable-infrastructure
dns-over-tls
mac-randomization
atomic-updates
privacy-by-default
fedora-bootc
image-based-linux
tpm
linux-distribution
```

### Search-friendly phrases (weave into descriptions / meta, don't spam)

- image-based / immutable Linux desktop
- atomic image upgrades; going back after a broken update was tested in a VM on
  23 December 2026, on a Nizho test build that is not released
- read-only root filesystem (composefs)
- system-level network privacy: encrypted DNS (DoT), MAC randomization
- per-app browser sandboxing with bubblewrap

# How to Get Peter Atsu Dotse Into Google — Complete Step-by-Step Guide

This guide explains exactly what to do after this repository is published as a GitHub Pages site.
Follow every step in order. Results typically appear in Google within 1–4 weeks.

---

## STEP 1: Enable GitHub Pages (Host the Website)

1. Go to: https://github.com/peteratsu/peter-atsu-dotse-/settings/pages
2. Under **Source**, select **Deploy from a branch**
3. Choose branch: `main` (or `claude/create-professional-profile-OYoTU` after merging the PR)
4. Folder: `/ (root)`
5. Click **Save**
6. Your site will be live at: `https://peteratsu.github.io/peter-atsu-dotse-/`

---

## STEP 2: Register with Google Search Console

Google Search Console is the official tool to tell Google about your site.

1. Go to: https://search.google.com/search-console/
2. Click **Add Property**
3. Enter URL: `https://peteratsu.github.io/peter-atsu-dotse-/`
4. Choose **HTML tag** verification method
5. Copy the meta tag that looks like:
   ```html
   <meta name="google-site-verification" content="YOUR_CODE_HERE" />
   ```
6. Add it to the `<head>` section of `index.html` (line 12, after the robots meta tag)
7. Commit and push the change
8. Back in Search Console, click **Verify**

---

## STEP 3: Submit Your Sitemap to Google

1. In Google Search Console, click **Sitemaps** in the left sidebar
2. Enter: `sitemap.xml`
3. Click **Submit**

This tells Google exactly which pages exist on the site.

---

## STEP 4: Request Immediate Indexing

1. In Google Search Console, click **URL Inspection** in the left sidebar
2. Enter: `https://peteratsu.github.io/peter-atsu-dotse-/`
3. Click **Request Indexing**

Google will crawl and index the page, usually within 1–3 days.

---

## STEP 5: Register with Bing Webmaster Tools

Bing powers many other search engines. Register separately:

1. Go to: https://www.bing.com/webmasters/
2. Click **Add a Site** and enter the GitHub Pages URL
3. Submit the sitemap: `sitemap.xml`

---

## STEP 6: Create LinkedIn and Other Professional Profiles

Google heavily weighs LinkedIn profiles for professional people searches.

- **LinkedIn:** https://www.linkedin.com/ — Create/update profile with full title: *"Head of Communications at Ghana National Chamber of Commerce and Industry (GNCCI)"*
- **Twitter/X:** Update bio with professional title and link to website
- **ResearchGate / Academia.edu:** If any publications exist
- **GNCCI Website:** Ensure your name and bio appear on the official GNCCI staff page (https://gncci.org)

---

## STEP 7: Build Backlinks (Most Important for Google Ranking)

Google ranks pages higher when other reputable sites link to them. Request:

- **GNCCI Website** — ask the web team to link to this profile from the staff/about page
- **Ghana Business news sites** — Graphic Business, B&FT, Citi Business News
- **LinkedIn posts** — Share the profile URL
- **Press releases** — Include the profile URL in GNCCI press releases

---

## STEP 8: Submit to Google's People Cards (Google Profile)

Google offers a "People Card" for public figures:

1. Search for your name on Google while signed into a Google account
2. Look for "Add yourself to Google Search" prompt
3. Fill in: Name, location (Accra, Ghana), profession (Head of Communications, GNCCI), website URL

---

## Timeline Expectations

| Action | Expected Outcome |
|--------|-----------------|
| GitHub Pages live | Immediately |
| Google Search Console verification | Same day |
| Sitemap submitted | Same day |
| Google indexes the page | 1–7 days |
| Name appears in Google search results | 1–2 weeks |
| Google Knowledge Panel (for public figures) | Months — requires significant online presence and Wikipedia article |
| Wikipedia article approved | Weeks–months — depends on sourcing |

---

## Important: Google Knowledge Panel

A Google Knowledge Panel (the info box that appears on the right side of search results) requires:

1. A **Wikipedia article** about the person (see `wikipedia-draft.md`)
2. **Multiple reliable sources** (news articles, official pages) that mention the person
3. A **strong online presence** across multiple platforms (LinkedIn, Twitter, GNCCI website)
4. **Time** — Knowledge Panels are earned, not requested

The fastest path to a Knowledge Panel:
1. Get published/quoted in major Ghanaian business media (Graphic Business, B&FT, Citi)
2. Have the GNCCI website feature a biography page
3. Submit and get the Wikipedia article approved
4. Be consistently named across all platforms with the exact same name and title

---

## Files Included in This Package

| File | Purpose |
|------|---------|
| `index.html` | Full professional profile website with SEO meta tags + JSON-LD |
| `style.css` | Professional Ghana-inspired styling |
| `sitemap.xml` | Tells Google which pages exist |
| `robots.txt` | Instructs search crawlers |
| `schema.json` | Google-readable structured data (Person entity) |
| `wikipedia-draft.md` | Wikipedia article draft ready for submission |
| `GOOGLE-INDEXING-GUIDE.md` | This guide |

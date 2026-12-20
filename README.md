# Qadeer Coffee Co Website

Static HTML, CSS, and JavaScript for https://qadeercoffee.co, hosted on GitHub Pages.

## Build and preview

Python 3 builds the deployment artifact; Node.js runs the redirect checks. No third-party packages are needed.

```sh
python3 scripts/build_site.py
python3 scripts/check_site.py
node scripts/check_redirects.js
python3 -m http.server 5173 --directory _site
```

Open http://localhost:5173/. Serve `_site`, rather than the repository root, to preview clean URLs and legacy redirects exactly as deployed.

## Public URLs

Edit the existing HTML source files. The build publishes them at these addresses:

| Source | Public URL |
| --- | --- |
| `index.html` | `/` |
| `coffee-catering-services.html` | `/coffee-catering-services/` |
| `wedding-coffee-catering-nj-nyc-pa.html` | `/wedding-coffee-catering/` |
| `corporate-coffee-catering-nyc-nj-pa.html` | `/corporate-coffee-catering/` |
| `conference-coffee-catering-trade-shows.html` | `/conference-coffee-catering/` |
| `privacy-policy.html` | `/privacy-policy/` |
| `terms-of-service.html` | `/terms-of-service/` |

Keep the trailing slash consistent in links, canonical tags, structured data, and the sitemap. Assets and cross-page links use paths starting with `/`, for this domain's root deployment.

Brand activations remains the corporate page's `#brand-activations` section. Menu, story, and quote links keep their existing section destinations. This change does not create new landing-page content.

## Existing links and conversion tracking

The build generates an immediate JavaScript redirect at each old `.html` landing-page URL. It preserves query strings (including ad tracking parameters) and section fragments, and uses `location.replace` to avoid back-button loops. Redirect pages also include an immediate meta refresh, canonical URL, and clickable fallback for browsers without JavaScript. The no-JavaScript fallback uses the clean destination without the original query or fragment.

The homepage redirects `/index.html` to `/` with JavaScript; its canonical URL remains `/` when JavaScript is disabled. GitHub Pages cannot configure HTTP 301 redirects. These are browser redirects, not server-side 301s. A future proxy or hosting migration can implement HTTP redirects using the same mapping.

`thank-you.html` stays at its existing address because form providers and conversion tracking rely on it. Its navigation and assets use the updated URLs. No analytics events or form configuration are changed.

When adding a public page, update `ROUTES` in `scripts/build_site.py`, its canonical URL, and `sitemap.xml`.

## Review and deployment

Pull requests run the build and link/redirect checks. The deployment job runs only for `main`, after a successful build. Branch changes remain unpublished until merged. GitHub Pages must use GitHub Actions as its source.

After merging, verify old and new URLs on the live domain, submit the updated sitemap in Google Search Console, and update Google Ads final URLs to the clean destinations to avoid redirect hops.

# IRONCLAD Supply — Industrial E-Commerce Demo

A responsive, frontend-only industrial equipment storefront built with HTML, CSS and vanilla JavaScript. No build step, backend, database, paid API or payment gateway is required.

## Run locally
Open `index.html` in a browser, or serve this folder with any static file server.

## Deploy to GitHub Pages
1. Push the repository to GitHub.
2. Open **Settings → Pages**.
3. Under **Build and deployment**, choose **GitHub Actions**.
4. The included workflow publishes the static site automatically after pushes to `main`.
5. Your site will be available at `https://<username>.github.io/<repository>/`.

The site uses hash-based routes, so direct navigation and refreshes work on GitHub Pages project subpaths.

## Included functionality
- 24 sample products across 9 categories and multiple brands.
- Product details, search, category/brand filters, price range and sorting.
- Responsive grid/list catalog display.
- Persistent cart and wishlist via localStorage.
- Quantity controls, shipping estimate and order summary.
- Simulated checkout and confirmation (no payment details collected).
- Contact form validation, FAQ accordions and demo order tracking.
- Responsive mobile navigation and toast feedback.

## Demo notes
Product prices, reviews, brand references, testimonials, tracking and order confirmations are illustrative. Cart, wishlist and recently viewed data are stored only in the visitor's browser. Contact and newsletter-style interactions do not transmit data. Product photography is loaded from Unsplash and requires an internet connection.

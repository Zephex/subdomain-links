# Subdomain Links

A small, self-contained page that lists subdomains as clickable cards, with an
optional JSON API so edits are shared with every visitor.

## Features

- Card grid of `https://<name>.<domain>` links, opened in new tabs
- Alphabetical sorting
- Search/filter box
- Light/dark theme
- Edit mode: add or remove subdomains from one textarea
- Optional shared storage: the list lives on the server, not in each browser

## Configuration

Copy `config.example.js` to `config.js` and set your values:

```js
window.SUBDOMAINS_CONFIG = {
  domain: "example.com",        // your domain
  api: "/api/subdomains",       // path to the JSON API, or "" to disable it
  subdomains: []                // initial list when no API data exists
};
```

`config.js` is listed in `.gitignore`, so your own domain and list never get
committed. With no API configured, edits are stored only in the current browser.

## Deploying the front end

Serve the directory as static files. For Caddy:

```caddyfile
example.com {
    root * /path/to/subdomain-links
    file_server
    encode gzip
}
```

## Sharing the list across visitors (optional)

The included Python API uses only the standard library. It listens on
`127.0.0.1:8766` and stores the list in `/var/lib/subdomains/subdomains.json`.

```sh
sudo install -d -m 0755 /opt/subdomains-api /var/lib/subdomains
sudo cp subs-api.py /opt/subdomains-api/server.py
sudo cp subs-api.service /etc/systemd/system/subdomains-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now subdomains-api
```

Add the proxy path to your Caddy site block:

```caddyfile
example.com {
    handle /api/subdomains {
        reverse_proxy 127.0.0.1:8766
    }
    root * /path/to/subdomain-links
    file_server
    encode gzip
}
```

Reload Caddy, then check with:

```sh
curl -s https://example.com/api/subdomains
```

The API validates input (lowercase letters, digits, dots and hyphens only),
deduplicates entries, caps the list at 500 items, and writes atomically. Anyone
who can load the page can edit the shared list, so put it behind authentication
if that matters for your use case.

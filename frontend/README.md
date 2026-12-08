# Wiremit Web Application

React and TypeScript frontend for the Wiremit
Transfer Service engineering demonstration.

## Development

Start the backend using Docker Compose from the
project root.

From this directory:

    npm ci
    npm run dev

Development URL: http://127.0.0.1:5173

## Validation

    npm run lint
    npm run build

## Docker

The production build is served by Nginx, which
also proxies API requests to the FastAPI service.

See the root README for full-stack setup instructions.
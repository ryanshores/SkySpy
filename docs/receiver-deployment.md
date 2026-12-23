# Split receiver deployment

Run Ultrafeeder and dump978 on the receiver using the [receiver guide](../deploy/receiver/README.md). The application host reads aircraft JSON on port 8081. Keep the receiver off public routes.

Every push to main publishes two multi-platform images for Linux AMD64 and ARM64 after all four native builds succeed.

- `ghcr.io/ryanshores/skyspy:latest` runs the API, workers and scheduler.
- `ghcr.io/ryanshores/skyspy-postgres:latest` provides PostgreSQL 16 with PostGIS and pgvector.

Use `docker compose -f docker-compose.images.yml build` for local builds. The default local image names are `skyspy:latest` and `skyspy-postgres:latest`. The registry build uses the default keyless basemap. Only supply VITE_CARTO_API_KEY to a local build if the key is suitable for embedding in a browser bundle.

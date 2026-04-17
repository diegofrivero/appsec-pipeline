#!/bin/sh

set -e

# -------------------------
# Detectar entorno
# -------------------------
if [ -d "/results" ]; then
  BASE_PATH="/results"
else
  BASE_PATH="./results"
fi

if [ -d "/repo" ]; then
  REPO_PATH="/repo"
else
  REPO_PATH="./repo"
fi

OUTPUT="$BASE_PATH/trivy-image.json"
TMP="$BASE_PATH/tmp-trivy.json"

echo "🐳 Starting Trivy image scan..."

# -------------------------
# Init output
# -------------------------
echo '{"Results":[]}' > "$OUTPUT"

# -------------------------
# Buscar docker-compose files
# -------------------------
echo "🔍 Searching docker-compose files in $REPO_PATH..."

COMPOSE_FILES=$(find "$REPO_PATH" -type f \( -name "docker-compose*.yml" -o -name "docker-compose*.yaml" \))

if [ -z "$COMPOSE_FILES" ]; then
  echo "⚠️ No docker-compose files found in $REPO_PATH"
  exit 0
fi

echo "📄 Compose files detected:"
echo "$COMPOSE_FILES"
echo ""

# -------------------------
# Extraer imágenes por archivo
# -------------------------
IMAGES=""

for file in $COMPOSE_FILES; do
  echo "🔍 Processing compose: $file"

  FILE_IMAGES=$(docker compose -f "$file" config 2>/dev/null \
    | grep 'image:' \
    | awk '{print $2}')

  if [ -n "$FILE_IMAGES" ]; then
    IMAGES="$IMAGES
$FILE_IMAGES"
  else
    echo "⚠️ No images found in $file"
  fi
done

# -------------------------
# Normalizar imágenes
# -------------------------
IMAGES=$(echo "$IMAGES" | sort -u | grep -v '^$')

if [ -z "$IMAGES" ]; then
  echo "⚠️ No images found in any compose file"
  exit 0
fi

echo ""
echo "📦 Images to scan:"
echo "$IMAGES"
echo ""

# -------------------------
# Loop de scan
# -------------------------
echo "$IMAGES" | while IFS= read -r img; do

  [ -z "$img" ] && continue

  echo "➡️ Scanning $img"

  RETRIES=3
  COUNT=0
  SUCCESS=0

  while [ $COUNT -lt $RETRIES ]; do
    if docker run --rm \
      -v /var/run/docker.sock:/var/run/docker.sock \
      aquasec/trivy:0.50.1 \
      image --scanners vuln --format json "$img" > "$TMP"; then

      SUCCESS=1
      break
    else
      COUNT=$((COUNT + 1))
      echo "⚠️ Retry $COUNT/$RETRIES for $img..."
      sleep 2
    fi
  done

  if [ $SUCCESS -eq 0 ]; then
    echo "❌ Failed to scan $img after $RETRIES attempts"
    continue
  fi

  # -------------------------
  # Merge con jq
  # -------------------------
  jq -s '{Results: (map(.Results) | add)}' "$OUTPUT" "$TMP" > "${OUTPUT}.new"
  mv "${OUTPUT}.new" "$OUTPUT"

done

echo ""
echo "✅ Trivy image scan completed"

# -------------------------
# Validación mínima
# -------------------------
COUNT=$(jq '.Results | length' "$OUTPUT")

echo "📊 Total image scan results: $COUNT"

if [ "$COUNT" -eq 0 ]; then
  echo "⚠️ No vulnerabilities found or scan empty"
fi

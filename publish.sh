#!/bin/bash
# =========================================
# Japan Life Hub - Manual Publish Script
# =========================================
# Usage: bash publish.sh
#   --lang ja    Generate Japanese content (default)
#   --lang en    Generate English content
#   --all        Generate both
# =========================================

set -e

LANG="${1:-ja}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "========================================="
echo "🏋️  Japan Content Site - Manual Publish"
echo "   Language: $LANG"
echo "========================================="

# Check Python
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "❌ Python not found. Please install Python 3.8+"
    exit 1
fi

PYTHON_CMD=$(command -v python3 || command -v python)

# Install requests if needed
$PYTHON_CMD -c "import requests" 2>/dev/null || {
    echo "📦 Installing requests..."
    $PYTHON_CMD -m pip install requests -q
}

echo ""
echo "📝 Generating content..."
case "$LANG" in
    ja)
        $PYTHON_CMD generate.py --lang ja --category all --count 3
        ;;
    en)
        $PYTHON_CMD generate.py --lang en --category all --count 3
        ;;
    all)
        $PYTHON_CMD generate.py --lang ja --category all --count 3
        $PYTHON_CMD generate.py --lang en --category all --count 3
        ;;
    *)
        echo "❌ Unknown language: $LANG"
        echo "Usage: bash publish.sh [ja|en|all]"
        exit 1
        ;;
esac

echo ""
echo "📦 Committing to git..."
git add -A
git commit -m "Auto-publish $(date +'%Y-%m-%d %H:%M')" || echo "No changes to commit"
git push origin main || echo "⚠️  Git push failed (check your remote)"

echo ""
echo "✅ Publish complete!"
echo "   Vercel will auto-deploy on next push."

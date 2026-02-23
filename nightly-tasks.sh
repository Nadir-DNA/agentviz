#!/bin/bash
# Nightly Tasks AgentViz - Exécute automatiquement

cd /home/nadir/openclaw-projet2-Agentviz

# 1. Pull des changements
git pull origin main

# 2. Installation dépendances
npm install

# 3. Tests E2E
npm run test:e2e 2>&1 | tee /tmp/agentviz-e2e-$(date +%Y%m%d).log

# 4. Build
npm run build 2>&1 | tee /tmp/agentviz-build-$(date +%Y%m%d).log

# 5. Rapport
node generate-nightly-report.js

echo "=== AgentViz Nightly $(date) ===" >> /home/nadir/openclaw-projet2-Agentviz/logs/nightly.log

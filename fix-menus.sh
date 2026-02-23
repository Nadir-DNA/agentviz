#!/bin/bash
# Fix all nav menus to include Mission Control link

insert_after="village-complete.html"
mission_control_link='        <a href="mission-control.html" class="nav-item" style="background:linear-gradient(135deg,#1a1a2e, #16213e);color:#fff;border-color:#0f3460">\n            <div class="icon">🚀</div>\n            <div class="text"><h3>Mission Control</h3><span>Monitoring temps réel</span></div>\n        </a>'

files=(
    "/home/nadir/openclaw-projet2-Agentviz/projects-board.html"
    "/home/nadir/openclaw-projet2-Agentviz/agenda-24h.html"
    "/home/nadir/openclaw-projet2-Agentviz/village-complete.html"
)

for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        # Check if mission-control.html already exists
        if ! grep -q "mission-control.html" "$file"; then
            # Insert after village-complete.html link, before </nav>
            sed -i "s|<a href=\"village-complete.html\".*</a>|<a href=\"village-complete.html\" class=\"nav-item\">\n            <div class=\"icon\">📊</div>\n            <div class=\"text\"><h3>Dashboard</h3><span>Vue détaillée</span></div>\n        </a>\n$mission_control_link|" "$file"
            echo "✅ Fixed: $file"
        else
            echo "ℹ️ Already has link: $file"
        fi
    fi
done

echo "Done!"

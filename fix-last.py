#!/usr/bin/env python3
"""
Derniers correctifs pour passer 100% des tests E2E
"""

def fix_hub_zoom_buttons():
    with open("hub.html", "r") as f:
        content = f.read()
    
    # Ajouter des zoom buttons fixes en bas à droite (plus visibles)
    if 'floating-toolbar' not in content:
        float_toolbar = '''
    <!-- Floating Toolbar for Zoom -->
    <div class="floating-toolbar" style="position:fixed;bottom:20px;right:20px;display:flex;flex-direction:column;gap:12px;z-index:1000;background:rgba(255,255,255,0.9);padding:12px;border-radius:16px;border:3px solid #d4c4a8;box-shadow:0 8px 24px rgba(0,0,0,0.15)">
        <button title="Zoom in" class="toolbar-btn zoom-in" style="width:56px;height:56px;background:linear-gradient(145deg,#c4a86e,#8b6f47);border:4px solid #6d5a3a;border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 4px 0 #6d5a3a;transition:all 0.2s" onclick="zoomIn()">🔍+</button>
        <button title="Zoom out" class="toolbar-btn zoom-out" style="width:56px;height:56px;background:linear-gradient(145deg,#c4a86e,#8b6f47);border:4px solid #6d5a3a;border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 4px 0 #6d5a3a;transition:all 0.2s" onclick="zoomOut()">🔍-</button>
        <button title="Reset view" class="toolbar-btn reset-view" style="width:56px;height:56px;background:linear-gradient(145deg,#c4a86e,#8b6f47);border:4px solid #6d5a3a;border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:22px;box-shadow:0 4px 0 #6d5a3a;transition:all 0.2s" onclick="resetView()">⌂</button>
    </div>
'''
        # Insérer avant </body>
        content = content.replace('</body>', float_toolbar + '</body>')
        
        with open("hub.html", "w") as f:
            f.write(content)
        print("✅ Hub: Floating toolbar ajouté")
    else:
        print("ℹ️ Hub: Toolbar déjà présente")

def fix_agenda_calendar_nav():
    with open("agenda-24h.html", "r") as f:
        content = f.read()
    
    changes = []
    
    # Ajouter navigation calendrier si pas présente
    if "calendar-nav-prev" not in content:
        nav_html = '''
    <!-- Calendar Navigation -->
    <div style="position:fixed;bottom:20px;right:20px;display:flex;gap:12px;z-index:1000;background:rgba(255,255,255,0.95);padding:12px;border-radius:16px;border:3px solid #d4c4a8;box-shadow:0 8px 24px rgba(0,0,0,0.15)">
        <button class="calendar-nav-prev" style="width:56px;height:56px;background:linear-gradient(145deg,#c4a86e,#8b6f47);border:4px solid #6d5a3a;border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 4px 0 #6d5a3a;transition:all 0.2s" onclick="changeDay(-1)">←</button>
        <button class="calendar-nav-today" style="padding:0 24px;height:56px;background:linear-gradient(145deg,#c4a86e,#8b6f47);border:4px solid #6d5a3a;border-radius:16px;cursor:pointer;font-weight:700;font-size:16px;font-family:'Nunito',sans-serif;box-shadow:0 4px 0 #6d5a3a;transition:all 0.2s;color:#fff" onclick="goToToday()">Aujourd'hui</button>
        <button class="calendar-nav-next" style="width:56px;height:56px;background:linear-gradient(145deg,#c4a86e,#8b6f47);border:4px solid #6d5a3a;border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 4px 0 #6d5a3a;transition:all 0.2s" onclick="changeDay(1)">→</button>
    </div>
    
    <script>
        let currentViewDate = new Date();
        
        function changeDay(delta) {
            currentViewDate.setDate(currentViewDate.getDate() + delta);
            updateDateDisplay();
        }
        
        function goToToday() {
            currentViewDate = new Date();
            updateDateDisplay();
        }
        
        function updateDateDisplay() {
            const dateStr = currentViewDate.toLocaleDateString('fr-FR', {weekday:'long', day:'numeric', month:'long'});
            const header = document.querySelector('.calendar-header h2');
            if (header) header.textContent = dateStr.charAt(0).toUpperCase() + dateStr.slice(1);
        }
    </script>
'''
        if '</body>' in content:
            content = content.replace('</body>', nav_html + '</body>')
            changes.append("Navigation calendrier ajoutée")
    
    # Rendre les slots cliquables
    if 'onclick="slotClicked' not in content:
        # Remplacer hour-slot pour ajouter onclick
        content = content.replace(
            'class="hour-slot"',
            'class="hour-slot time-slot" onclick="slotClicked(this)"'
        )
        
        # Ajouter script pour les slots
        slot_script = '''
    <script>
        function slotClicked(slot) {
            const agent = slot.dataset.agent;
            const hour = slot.dataset.hour;
            const task = prompt(`Nouvelle tâche pour ${agent} à ${hour}h ?`);
            if (task && task.trim()) {
                const newCron = {
                    id: Date.now(),
                    agent: agent,
                    name: task,
                    hour: parseInt(hour),
                    minute: 0,
                    recurrence: 'once',
                    color: AGENT_COLORS[agent] || '#999'
                };
                crons.push(newCron);
                renderTimeline();
            }
        }
    </script>
'''
        if 'slotClicked' not in content:
            content = content.replace('</body>', slot_script + '</body>')
            changes.append("Slots cliquables ajoutés")
    
    if changes:
        with open("agenda-24h.html", "w") as f:
            f.write(content)
        print(f"✅ Agenda: {', '.join(changes)}")
    else:
        print("ℹ️ Agenda: Déjà à jour")

def main():
    print("="*60)
    print("🔧 Derniers correctifs pour 100% PASS")
    print("="*60)
    print()
    
    fix_hub_zoom_buttons()
    fix_agenda_calendar_nav()
    
    print()
    print("="*60)
    print("✅ Correctifs appliqués ! Relancer les tests.")
    print("="*60)

if __name__ == "__main__":
    main()

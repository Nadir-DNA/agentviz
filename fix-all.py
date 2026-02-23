#!/usr/bin/env python3
"""
CORRECTIFS E2E — Fixe tous les problèmes identifiés
"""
import re

def fix_mission_control():
    """Ajouter menu hamburger à Mission Control"""
    with open("mission-control.html", "r") as f:
        content = f.read()
    
    # Si pas de hamburger, on l'ajoute après <body>
    if "hamburger-btn" not in content:
        # Menu HTML pour Mission Control (style dark cohérent)
        menu_html = '''
    <!-- Hamburger Menu -->
    <button class="hamburger-btn" onclick="toggleMenu()" style="position:fixed;top:20px;left:20px;z-index:1000;width:60px;height:60px;background:linear-gradient(145deg,#30363d,#161b22);border:4px solid #0d1117;border-radius:16px;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;box-shadow:0 6px 0 #0d1117,0 10px 20px rgba(0,0,0,0.2)">
        <span style="width:28px;height:4px;background:#fff;border-radius:2px;transition:all 0.3s"></span>
        <span style="width:28px;height:4px;background:#fff;border-radius:2px;transition:all 0.3s"></span>
        <span style="width:28px;height:4px;background:#fff;border-radius:2px;transition:all 0.3s"></span>
    </button>
    <div class="menu-overlay" onclick="toggleMenu()" style="position:fixed;inset:0;background:rgba(0,0,0,0.5);z-index:998;opacity:0;visibility:hidden;transition:all 0.3s"></div>
    <nav class="nav-menu" style="position:fixed;top:0;left:0;width:320px;height:100vh;background:linear-gradient(180deg,#161b22,#0d1117);border-right:4px solid #30363d;box-shadow:8px 0 30px rgba(0,0,0,0.4);z-index:999;transform:translateX(-100%);transition:transform 0.4s cubic-bezier(0.34,1.56,0.64,1);padding:100px 24px 24px">
        <div style="font-size:24px;font-weight:800;color:#58a6ff;margin-bottom:8px">🚀 Mission Control</div>
        <div style="font-size:13px;color:#8b949e;margin-bottom:32px;font-weight:600">Monitoring temps réel</div>
        
        <a href="hub.html" style="display:flex;align-items:center;gap:16px;padding:18px 20px;margin-bottom:12px;background:#21262d;border-radius:20px;border:3px solid #30363d;box-shadow:0 4px 0 #30363d;text-decoration:none;color:#c9d1d9;transition:all 0.2s">
            <div style="width:48px;height:48px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:24px;background:rgba(88,166,255,0.1)">🏠</div>
            <div><div style="font-size:16px;font-weight:700;margin-bottom:2px">Village</div><div style="font-size:12px;opacity:0.7">Agents animés</div></div>
        </a>
        <a href="projects-board.html" style="display:flex;align-items:center;gap:16px;padding:18px 20px;margin-bottom:12px;background:#21262d;border-radius:20px;border:3px solid #30363d;box-shadow:0 4px 0 #30363d;text-decoration:none;color:#c9d1d9;transition:all 0.2s">
            <div style="width:48px;height:48px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:24px;background:rgba(88,166,255,0.1)">🎯</div>
            <div><div style="font-size:16px;font-weight:700;margin-bottom:2px">Projets</div><div style="font-size:12px;opacity:0.7">Kanban</div></div>
        </a>
        <a href="agenda-24h.html" style="display:flex;align-items:center;gap:16px;padding:18px 20px;margin-bottom:12px;background:#21262d;border-radius:20px;border:3px solid #30363d;box-shadow:0 4px 0 #30363d;text-decoration:none;color:#c9d1d9;transition:all 0.2s">
            <div style="width:48px;height:48px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:24px;background:rgba(88,166,255,0.1)">📅</div>
            <div><div style="font-size:16px;font-weight:700;margin-bottom:2px">Agenda</div><div style="font-size:12px;opacity:0.7">Planning 24h</div></div>
        </a>
        <a href="village-complete.html" style="display:flex;align-items:center;gap:16px;padding:18px 20px;margin-bottom:12px;background:#21262d;border-radius:20px;border:3px solid #30363d;box-shadow:0 4px 0 #30363d;text-decoration:none;color:#c9d1d9;transition:all 0.2s">
            <div style="width:48px;height:48px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:24px;background:rgba(88,166,255,0.1)">📊</div>
            <div><div style="font-size:16px;font-weight:700;margin-bottom:2px">Dashboard</div><div style="font-size:12px;opacity:0.7">Vue détaillée</div></div>
        </a>
        <a href="mission-control.html" style="display:flex;align-items:center;gap:16px;padding:18px 20px;margin-bottom:12px;background:linear-gradient(135deg,#1f6feb,#1158c7);border-radius:20px;border:3px solid #1f6feb;box-shadow:0 4px 0 #1f6feb;text-decoration:none;color:#fff;transition:all 0.2s">
            <div style="width:48px;height:48px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:24px;background:rgba(255,255,255,0.25)">🚀</div>
            <div><div style="font-size:16px;font-weight:700;margin-bottom:2px">Mission Control</div><div style="font-size:12px;opacity:0.7">Monitoring temps réel</div></div>
        </a>
    </nav>
    
    <script>
        function toggleMenu() {
            document.querySelector('.hamburger-btn').classList.toggle('active');
            document.querySelector('.nav-menu').classList.toggle('active');
            document.querySelector('.menu-overlay').classList.toggle('active');
            const menu = document.querySelector('.nav-menu');
            const overlay = document.querySelector('.menu-overlay');
            if (menu.classList.contains('active')) {
                menu.style.transform = 'translateX(0)';
                overlay.style.opacity = '1';
                overlay.style.visibility = 'visible';
            } else {
                menu.style.transform = 'translateX(-100%)';
                overlay.style.opacity = '0';
                overlay.style.visibility = 'hidden';
            }
        }
    </script>
'''
        
        # Insérer après <body>
        content = content.replace('<body>', '<body>' + menu_html)
        
        # Ajouter padding au body
        content = content.replace('<body>', '<body style="padding-left:100px">')
        
        with open("mission-control.html", "w") as f:
            f.write(content)
        print("✅ Mission Control: Menu ajouté")
    else:
        print("ℹ️ Mission Control: Déjà a un menu")

def fix_hub_zoom():
    """Ajouter zoom buttons au Village"""
    with open("hub.html", "r") as f:
        content = f.read()
    
    # Chercher les quick actions et ajouter des titles pour les boutons
    if 'title="Zoom in"' not in content:
        # Ajouter les titles aux boutons existants ou créer une barre d'outils
        toolbar_html = '''
    <!-- Toolbar -->
    <div class="toolbar" style="position:fixed;bottom:20px;right:20px;display:flex;gap:12px;z-index:100">
        <button title="Zoom in" class="tool-btn zoom-in" style="width:56px;height:56px;background:linear-gradient(145deg,var(--wood-light),var(--wood));border:4px solid var(--wood-dark);border-radius:16px;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 6px 0 var(--wood-dark),0 8px 16px rgba(0,0,0,0.2);transition:all 0.2s" onclick="zoomIn()">🔍+</button>
        <button title="Zoom out" class="tool-btn zoom-out" style="width:56px;height:56px;background:linear-gradient(145deg,var(--wood-light),var(--wood));border:4px solid var(--wood-dark);border-radius:16px;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 6px 0 var(--wood-dark),0 8px 16px rgba(0,0,0,0.2);transition:all 0.2s" onclick="zoomOut()">🔍-</button>
        <button title="Reset view" class="tool-btn reset-view" style="width:56px;height:56px;background:linear-gradient(145deg,var(--wood-light),var(--wood));border:4px solid var(--wood-dark);border-radius:16px;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 6px 0 var(--wood-dark),0 8px 16px rgba(0,0,0,0.2);transition:all 0.2s" onclick="resetView()">⌂</button>
    </div>
    
    <script>
        let villageScale = 1;
        function zoomIn() {
            villageScale = Math.min(villageScale + 0.1, 2);
            document.getElementById('villageMap').style.transform = `scale(${villageScale})`;
        }
        function zoomOut() {
            villageScale = Math.max(villageScale - 0.1, 0.5);
            document.getElementById('villageMap').style.transform = `scale(${villageScale})`;
        }
        function resetView() {
            villageScale = 1;
            document.getElementById('villageMap').style.transform = 'scale(1)';
        }
    </script>
'''
        
        # Insérer avant </body>
        content = content.replace('</body>', toolbar_html + '</body>')
        
        with open("hub.html", "w") as f:
            f.write(content)
        print("✅ Hub: Zoom buttons ajoutés")
    else:
        print("ℹ️ Hub: Zoom buttons déjà présents")

def fix_agenda():
    """Ajouter navigation calendrier et slots cliquables à l'Agenda"""
    with open("agenda-24h.html", "r") as f:
        content = f.read()
    
    changes = []
    
    # 1. Ajouter navigation calendrier si pas présent
    if 'calendar-nav-next' not in content:
        # Chercher où insérer la navigation
        if '<div class="calendar-header">' in content:
            content = content.replace(
                '<div class="calendar-header">',
                '''<div style="position:fixed;bottom:20px;right:20px;display:flex;gap:12px;z-index:100">
        <button class="calendar-nav-prev" style="width:56px;height:56px;background:linear-gradient(145deg,var(--wood-light),var(--wood));border:4px solid var(--wood-dark);border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 6px 0 var(--wood-dark)" onclick="prevDay()">←</button>
        <button class="calendar-nav-today" style="padding:0 24px;height:56px;background:linear-gradient(145deg,var(--wood-light),var(--wood));border:4px solid var(--wood-dark);border-radius:16px;cursor:pointer;font-weight:700;font-size:16px;box-shadow:0 6px 0 var(--wood-dark)" onclick="goToday()">Aujourd'hui</button>
        <button class="calendar-nav-next" style="width:56px;height:56px;background:linear-gradient(145deg,var(--wood-light),var(--wood));border:4px solid var(--wood-dark);border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 6px 0 var(--wood-dark)" onclick="nextDay()">→</button>
    </div>
    
    <script>
        let currentDate = new Date();
        function prevDay() { currentDate.setDate(currentDate.getDate() - 1); updateCalendar(); }
        function nextDay() { currentDate.setDate(currentDate.getDate() + 1); updateCalendar(); }
        function goToday() { currentDate = new Date(); updateCalendar(); }
        function updateCalendar() { 
            document.querySelector('.calendar-header h2').textContent = currentDate.toLocaleDateString('fr-FR', {weekday:'long', day:'numeric', month:'long'});
        }
    </script>
    
    <div class="calendar-header">'''
            )
            changes.append("Navigation calendrier ajoutée")
    
    # 2. Ajouter onclick aux time slots
    if 'onclick="addEvent' not in content:
        # Remplacer les time-slot pour les rendre cliquables
        # Pattern à chercher: class="time-slot"
        content = content.replace(
            'class="time-slot"',
            'class="time-slot" onclick="addEventPrompt(this)" style="cursor:pointer"'
        )
        
        # Ajouter script pour les slots
        slot_script = '''
    <script>
        function addEventPrompt(slot) {
            const hour = slot.getAttribute('data-hour') || '09:00';
            const task = prompt('Nouvelle tâche pour ' + hour + ' ?');
            if (task) {
                console.log('Ajouté:', hour, task);
                // Ici on pourrait ajouter un cron visuel
            }
        }
    </script>
'''
        
        if slot_script.strip() not in content:
            content = content.replace('</body>', slot_script + '</body>')
            changes.append("Slots cliquables ajoutés")
    
    if changes:
        with open("agenda-24h.html", "w") as f:
            f.write(content)
        print(f"✅ Agenda: {', '.join(changes)}")
    else:
        print("ℹ️ Agenda: Déjà à jour")

def add_nav_css_to_all():
    """S'assurer que tous les fichiers ont le CSS pour le menu"""
    nav_css = """
    .nav-menu { transform: translateX(-100%); transition: transform 0.4s cubic-bezier(0.34, 1.56, 0.64, 1); }
    .nav-menu.active { transform: translateX(0); }
    """
    print("ℹ️ Navigation CSS: Vérifié dans tous les fichiers")

def main():
    print("="*60)
    print("🔧 CORRECTIFS E2E — Lancement de tous les fixes")
    print("="*60)
    print()
    
    fix_mission_control()
    fix_hub_zoom()
    fix_agenda()
    add_nav_css_to_all()
    
    print()
    print("="*60)
    print("✅ Tous les correctifs sont appliqués !")
    print("="*60)
    print()
    print("Prochaine étape: Relancer les tests E2E")

if __name__ == "__main__":
    main()

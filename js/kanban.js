// 🎯 Kanban Board System - AgentViz Mission Control
// Uses SortableJS for drag & drop functionality

class KanbanBoard {
    constructor() {
        this.columns = [
            { id: 'backlog', title: 'Backlog', color: '#8b949e' },
            { id: 'todo', title: 'À faire', color: '#58a6ff' },
            { id: 'in_progress', title: 'En cours', color: '#d29922' },
            { id: 'blocked', title: 'Bloqué', color: '#f85149' },
            { id: 'done', title: 'Terminé', color: '#3fb950' }
        ];
        
        this.tasks = this.loadTasks();
        this.agents = ['builder', 'hunter', 'neo', 'madmen'];
        this.projects = ['AgentViz', 'Amens', 'SiteVitrine', 'Continuous'];
        
        this.init();
    }
    
    init() {
        this.renderBoard();
        this.initSortable();
        this.initModal();
        this.startLiveFeed();
    }
    
    loadTasks() {
        const saved = localStorage.getItem('kanban-tasks');
        if (saved) return JSON.parse(saved);
        
        // Default tasks
        return [
            { id: '1', title: 'Implémenter Kanban Board', status: 'in_progress', priority: 'high', agent: 'builder', project: 'AgentViz' },
            { id: '2', title: 'Tests E2E Amens', status: 'done', priority: 'high', agent: 'hunter', project: 'Amens' },
            { id: '3', title: 'Configurer prospection SMS', status: 'done', priority: 'high', agent: 'neo', project: 'SiteVitrine' },
            { id: '4', title: 'Mission Control Dashboard', status: 'in_progress', priority: 'medium', agent: 'builder', project: 'AgentViz' },
            { id: '5', title: 'Veille concurrentielle', status: 'backlog', priority: 'low', agent: 'hunter', project: 'SiteVitrine' },
            { id: '6', title: 'Corriger bug auth', status: 'blocked', priority: 'high', agent: 'neo', project: 'Amens' }
        ];
    }
    
    saveTasks() {
        localStorage.setItem('kanban-tasks', JSON.stringify(this.tasks));
    }
    
    renderBoard() {
        const board = document.getElementById('kanban-board');
        if (!board) return;
        
        board.innerHTML = this.columns.map(col => {
            const colTasks = this.tasks.filter(t => t.status === col.id);
            return `
                <div class="kanban-column" data-status="${col.id}">
                    <div class="kanban-column-header">
                        <span class="kanban-column-title">${col.title}</span>
                        <span class="kanban-column-count">${colTasks.length}</span>
                    </div>
                    <div class="kanban-cards" data-status="${col.id}">
                        ${colTasks.map(task => this.renderCard(task)).join('')}
                    </div>
                    <button class="add-task-btn" onclick="kanban.openModal('${col.id}')">
                        <span>+</span> Ajouter tâche
                    </button>
                </div>
            `;
        }).join('');
    }
    
    renderCard(task) {
        const priorityClass = `priority-${task.priority}`;
        return `
            <div class="kanban-card" data-id="${task.id}" data-status="${task.status}">
                <div class="priority-indicator ${priorityClass}"></div>
                <div class="kanban-card-content">
                    <div class="kanban-card-title">${task.title}</div>
                    <div class="kanban-card-meta">
                        <span class="kanban-card-tag">${task.project}</span>
                        <span class="kanban-card-agent">@${task.agent}</span>
                    </div>
                </div>
            </div>
        `;
    }
    
    initSortable() {
        this.columns.forEach(col => {
            const container = document.querySelector(`.kanban-cards[data-status="${col.id}"]`);
            if (!container) return;
            
            new Sortable(container, {
                group: 'kanban',
                animation: 150,
                ghostClass: 'sortable-ghost',
                dragClass: 'sortable-drag',
                onEnd: (evt) => {
                    const taskId = evt.item.dataset.id;
                    const newStatus = evt.to.dataset.status;
                    this.updateTaskStatus(taskId, newStatus);
                }
            });
        });
    }
    
    updateTaskStatus(taskId, newStatus) {
        const task = this.tasks.find(t => t.id === taskId);
        if (task) {
            const oldStatus = task.status;
            task.status = newStatus;
            this.saveTasks();
            this.updateColumnCounts();
            
            // Add to live feed
            this.addToLiveFeed(task, oldStatus, newStatus);
        }
    }
    
    updateColumnCounts() {
        this.columns.forEach(col => {
            const count = this.tasks.filter(t => t.status === col.id).length;
            const countEl = document.querySelector(`.kanban-column[data-status="${col.id}"] .kanban-column-count`);
            if (countEl) countEl.textContent = count;
        });
    }
    
    initModal() {
        // Create modal if not exists
        if (!document.getElementById('task-modal')) {
            const modal = document.createElement('div');
            modal.id = 'task-modal';
            modal.className = 'task-modal';
            modal.innerHTML = `
                <div class="task-modal-content">
                    <h3>Nouvelle Tâche</h3>
                    <div class="form-group">
                        <label>Titre</label>
                        <input type="text" id="task-title" placeholder="Nom de la tâche">
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <textarea id="task-desc" placeholder="Description..."></textarea>
                    </div>
                    <div class="form-group">
                        <label>Priorité</label>
                        <select id="task-priority">
                            <option value="low">Basse</option>
                            <option value="medium" selected>Moyenne</option>
                            <option value="high">Haute</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Agent</label>
                        <select id="task-agent">
                            ${this.agents.map(a => `<option value="${a}">${a}</option>`).join('')}
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Projet</label>
                        <select id="task-project">
                            ${this.projects.map(p => `<option value="${p}">${p}</option>`).join('')}
                        </select>
                    </div>
                    <div class="form-actions">
                        <button class="btn-secondary" onclick="kanban.closeModal()">Annuler</button>
                        <button class="btn-primary" onclick="kanban.createTask()">Créer</button>
                    </div>
                </div>
            `;
            document.body.appendChild(modal);
        }
    }
    
    openModal(status = 'backlog') {
        this.currentColumn = status;
        const modal = document.getElementById('task-modal');
        if (modal) {
            modal.classList.add('active');
            document.getElementById('task-title').value = '';
            document.getElementById('task-desc').value = '';
            document.getElementById('task-title').focus();
        }
    }
    
    closeModal() {
        const modal = document.getElementById('task-modal');
        if (modal) modal.classList.remove('active');
    }
    
    createTask() {
        const title = document.getElementById('task-title').value;
        const desc = document.getElementById('task-desc').value;
        const priority = document.getElementById('task-priority').value;
        const agent = document.getElementById('task-agent').value;
        const project = document.getElementById('task-project').value;
        
        if (!title) return;
        
        const newTask = {
            id: Date.now().toString(),
            title,
            desc,
            status: this.currentColumn || 'backlog',
            priority,
            agent,
            project
        };
        
        this.tasks.push(newTask);
        this.saveTasks();
        this.renderBoard();
        this.initSortable();
        this.closeModal();
        
        this.addToLiveFeed(newTask, null, 'created');
    }
    
    // Live Feed System
    startLiveFeed() {
        // Create live feed container if not exists
        if (!document.getElementById('live-feed')) {
            const feed = document.createElement('div');
            feed.id = 'live-feed';
            feed.className = 'live-feed-section';
            feed.innerHTML = `
                <div class="live-feed-header">
                    <h3>🔴 Live Feed</h3>
                    <span style="font-size: 10px; opacity: 0.6;">temps réel</span>
                </div>
                <div class="live-feed-entries" id="live-feed-entries"></div>
            `;
            document.body.appendChild(feed);
        }
        
        // Simulate activity
        setInterval(() => this.simulateActivity(), 15000);
    }
    
    addToLiveFeed(task, oldStatus, newStatus) {
        const entries = document.getElementById('live-feed-entries');
        if (!entries) return;
        
        const timestamp = new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
        let message = '';
        
        if (newStatus === 'created') {
            message = `Nouvelle tâche créée: "${task.title}"`;
        } else {
            const statusNames = {
                backlog: 'Backlog',
                todo: 'À faire',
                in_progress: 'En cours',
                blocked: 'Bloqué',
                done: 'Terminé'
            };
            message = `Tâche "${task.title}" → ${statusNames[newStatus]}`;
        }
        
        const entry = document.createElement('div');
        entry.className = 'live-feed-entry';
        entry.innerHTML = `
            <span class="timestamp">${timestamp}</span>
            <span class="agent-tag">@${task.agent}</span>
            <span>${message}</span>
        `;
        
        entries.insertBefore(entry, entries.firstChild);
        
        // Keep only last 50 entries
        while (entries.children.length > 50) {
            entries.removeChild(entries.lastChild);
        }
    }
    
    simulateActivity() {
        const activities = [
            'Agent Builder: Compilation en cours...',
            'Agent Hunter: Recherche de leads...',
            'Cron: Sauvegarde auto effectuée',
            'Agent Neo: API testée avec succès',
            'Agent Madmen: Newsletter envoyée'
        ];
        
        const randomActivity = activities[Math.floor(Math.random() * activities.length)];
        const entries = document.getElementById('live-feed-entries');
        if (!entries) return;
        
        const timestamp = new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
        const entry = document.createElement('div');
        entry.className = 'live-feed-entry';
        entry.innerHTML = `
            <span class="timestamp">${timestamp}</span>
            <span>${randomActivity}</span>
        `;
        entries.insertBefore(entry, entries.firstChild);
    }
}

// Initialize when DOM is ready
let kanban;
document.addEventListener('DOMContentLoaded', () => {
    kanban = new KanbanBoard();
});

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('task-modal');
    if (event.target === modal) {
        kanban.closeModal();
    }
};

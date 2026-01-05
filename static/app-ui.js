/**
 * RouteOptimizer - UI Helper Functions
 * Non-breaking UI enhancements that don't interfere with existing logic
 */

(function() {
    'use strict';

    // ==========================================
    // Theme Management
    // ==========================================
    
    function initTheme() {
        // Check for saved theme preference or default to system preference
        const savedTheme = localStorage.getItem('theme');
        const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
        const initialTheme = savedTheme || (systemPrefersDark ? 'dark' : 'light');
        
        setTheme(initialTheme);
        
        // Listen for system theme changes (if no saved preference)
        if (!savedTheme) {
            window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
                if (!localStorage.getItem('theme')) {
                    setTheme(e.matches ? 'dark' : 'light');
                }
            });
        }
    }
    
    function setTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        updateThemeIcon(theme);
    }
    
    function toggleTheme() {
        const currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        setTheme(newTheme);
    }
    
    function updateThemeIcon(theme) {
        const icon = document.getElementById('theme-icon');
        if (icon) {
            icon.textContent = theme === 'dark' ? '🌙' : '☀️';
        }
        const button = document.getElementById('theme-toggle');
        if (button) {
            button.setAttribute('aria-pressed', theme === 'dark' ? 'false' : 'true');
        }
    }
    
    // ==========================================
    // Tab Management
    // ==========================================
    
    function initTabs() {
        const tabs = document.querySelectorAll('.app-tab');
        const panels = document.querySelectorAll('.tab-panel');
        
        tabs.forEach(tab => {
            tab.addEventListener('click', function() {
                const targetPanel = this.getAttribute('data-panel');
                
                // Update tab states
                tabs.forEach(t => {
                    t.classList.remove('active');
                    t.setAttribute('aria-selected', 'false');
                });
                this.classList.add('active');
                this.setAttribute('aria-selected', 'true');
                
                // Update panel states
                panels.forEach(p => {
                    p.classList.remove('active');
                });
                const target = document.getElementById(targetPanel);
                if (target) {
                    target.classList.add('active');
                }
                
                // Trigger resize for map if switching to map tab
                if (targetPanel === 'map-tab' && window.map && typeof google !== 'undefined') {
                    setTimeout(() => {
                        google.maps.event.trigger(window.map, 'resize');
                    }, 100);
                }
            });
        });
    }
    
    // ==========================================
    // Toast Notifications
    // ==========================================
    
    function createToastContainer() {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.className = 'toast-container';
            document.body.appendChild(container);
        }
        return container;
    }
    
    function showToast(message, type = 'info', duration = 5000) {
        const container = createToastContainer();
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.setAttribute('role', 'alert');
        toast.setAttribute('aria-live', 'polite');
        
        const messageEl = document.createElement('div');
        messageEl.className = 'toast-message';
        messageEl.textContent = message;
        
        const closeBtn = document.createElement('button');
        closeBtn.className = 'toast-close';
        closeBtn.innerHTML = '×';
        closeBtn.setAttribute('aria-label', 'Close notification');
        closeBtn.onclick = () => removeToast(toast);
        
        toast.appendChild(messageEl);
        toast.appendChild(closeBtn);
        container.appendChild(toast);
        
        // Auto-dismiss
        if (duration > 0) {
            setTimeout(() => removeToast(toast), duration);
        }
        
        return toast;
    }
    
    function removeToast(toast) {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 300);
    }
    
    // ==========================================
    // Traffic Toggle Adapter
    // ==========================================
    
    function attachTrafficToggle() {
        const checkbox = document.getElementById('trafficLayerToggle');
        if (!checkbox) return;
        
        // Use existing toggleTrafficLayer function if available
        checkbox.addEventListener('change', function() {
            if (typeof toggleTrafficLayer === 'function') {
                toggleTrafficLayer();
            } else if (window.trafficLayer && window.map) {
                // Fallback: direct control
                if (this.checked) {
                    window.trafficLayer.setMap(window.map);
                } else {
                    window.trafficLayer.setMap(null);
                }
            }
        });
    }
    
    // ==========================================
    // Initialize on DOM Ready
    // ==========================================
    
    function init() {
        initTheme();
        initTabs();
        attachTrafficToggle();
        
        // Expose theme toggle globally (for existing onclick handlers)
        window.toggleTheme = toggleTheme;
        
        // Expose toast function globally
        window.showToast = showToast;
    }
    
    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
    
    // Expose functions for external use
    window.UIHelpers = {
        initTheme,
        setTheme,
        toggleTheme,
        showToast,
        initTabs
    };
    
})();


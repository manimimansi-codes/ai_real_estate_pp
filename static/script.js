// static/script.js
// 3D tilt effect for the house image
document.addEventListener('DOMContentLoaded', function() {
    const img3d = document.querySelector('.img-3d');
    if (img3d) {
        img3d.addEventListener('mousemove', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            const rotateX = (y - centerY) / 20;
            const rotateY = (centerX - x) / 20;
            this.style.transform = `rotateY(${rotateY}deg) rotateX(${rotateX}deg) scale(1.02)`;
        });
        
        img3d.addEventListener('mouseleave', function() {
            this.style.transform = 'rotateY(0deg) rotateX(0deg) scale(1)';
        });
    }
    
    // Form validation with animations
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const inputs = this.querySelectorAll('input[required], select[required]');
            let valid = true;
            inputs.forEach(input => {
                if (!input.value.trim()) {
                    input.style.borderColor = '#ff4444';
                    input.style.animation = 'shake 0.3s ease-in-out';
                    setTimeout(() => {
                        input.style.animation = '';
                    }, 300);
                    valid = false;
                } else {
                    input.style.borderColor = '#ddd';
                }
            });
            if (!valid) {
                e.preventDefault();
                alert('Please fill all required fields!');
            }
        });
    });
    
    // Add shake animation
    const style = document.createElement('style');
    style.textContent = `
        @keyframes shake {
            0%, 100% { transform: translateX(0); }
            25% { transform: translateX(-5px); }
            75% { transform: translateX(5px); }
        }
    `;
    document.head.appendChild(style);
    
    // Real-time price preview simulation (optional feature)
    const priceInputs = document.querySelectorAll('.predict-container input, .predict-container select');
    if (priceInputs.length > 0) {
        const simulatePreview = () => {
            const area = document.querySelector('input[name="area"]')?.value;
            const bedrooms = document.querySelector('input[name="bedrooms"]')?.value;
            if (area && bedrooms) {
                // Just a fun visual feedback - actual prediction is server-side
                const preview = document.querySelector('.price-preview');
                if (!preview) {
                    const btn = document.querySelector('.predict-btn');
                    const div = document.createElement('div');
                    div.className = 'price-preview';
                    div.style.cssText = 'margin-top:10px; font-size:12px; color:#666; text-align:center;';
                    btn.parentNode.insertBefore(div, btn.nextSibling);
                }
            }
        };
        priceInputs.forEach(input => input.addEventListener('input', simulatePreview));
    }
});
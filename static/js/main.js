document.addEventListener('DOMContentLoaded', function () {

    // ── Product image gallery ──────────────────────────────
    const thumbnails = document.querySelectorAll('.product-thumbnail');
    const mainImage  = document.getElementById('main-product-image');

    thumbnails.forEach(thumb => {
        thumb.addEventListener('click', function () {
            if (mainImage) mainImage.src = this.src;
            thumbnails.forEach(t => t.classList.remove('active'));
            this.classList.add('active');
        });
    });

    // ── Quantity input controls ───────────────────────────
    document.querySelectorAll('[data-quantity]').forEach(btn => {
        btn.addEventListener('click', function () {
            const input = this.closest('.input-group').querySelector('input[name="quantity"]');
            let val = parseInt(input.value) || 1;
            if (this.dataset.quantity === '+') val = Math.min(val + 1, 99);
            if (this.dataset.quantity === '-') val = Math.max(val - 1, 1);
            input.value = val;
        });
    });

    // ── Wishlist toggle (product cards & list pages) ──────
    const csrf = document.cookie.match(/csrftoken=([^;]+)/)?.[1] ?? '';

    // detail.html o'zining handler'ini o'zi boshqaradi,
    // bu handler faqat product_card va wishlist sahifasidagi tugmalar uchun
    document.querySelectorAll('.wish-toggle-btn:not(#detail-wish-btn)').forEach(btn => {
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const url       = this.dataset.url;
            const icon      = this.querySelector('i');

            fetch(url, {
                method: 'POST',
                headers: {
                    'x-requested-with': 'XMLHttpRequest',
                    'X-CSRFToken': csrf,
                },
            })
            .then(r => {
                if (r.status === 401) {
                    window.location.href = '/accounts/login/?next=' + window.location.pathname;
                    return null;
                }
                return r.json();
            })
            .then(data => {
                if (!data) return;

                const isAdded = data.status === 'added';

                // Ikonkani almashtirish
                if (icon) {
                    icon.className = isAdded ? 'bi bi-heart-fill' : 'bi bi-heart';
                    icon.style.color = isAdded ? '#dc3545' : '#6c757d';
                }

                // Tugma title
                this.title = isAdded
                    ? 'Sevimlilardan o\'chirish'
                    : 'Sevimlilarga qo\'shish';

                // Navbar badge yangilash
                updateWishBadge(data.count);
            })
            .catch(console.error);
        });
    });

    function updateWishBadge(count) {
        const badge = document.getElementById('wishlist-badge');
        if (!badge) return;
        badge.textContent = count;
        badge.style.display = count > 0 ? 'flex' : 'none';
    }

});

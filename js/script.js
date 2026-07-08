// Get elements
const mailIcon = document.getElementById('mailIcon');
const popupModal = document.getElementById('popupModal');
const closeBtn = document.querySelector('.close-btn');

if (mailIcon && popupModal) {
    mailIcon.addEventListener('click', (e) => {
        e.preventDefault();
        popupModal.style.display = 'flex';
    });
}

if (closeBtn && popupModal) {
    closeBtn.addEventListener('click', () => {
        popupModal.style.display = 'none';
    });
}

window.addEventListener('click', (event) => {
    if (event.target === popupModal) {
        popupModal.style.display = 'none';
    }
});

const subscriptionForm = document.getElementById('subscriptionForm');

if (subscriptionForm && popupModal) {
    subscriptionForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const emailInput = document.getElementById('email');
        const email = emailInput ? emailInput.value : '';
        alert(`Thank you for subscribing with ${email}!`);
        popupModal.style.display = 'none';
    });
}

const shopNowBtn = document.querySelector('.shop-now-btn');

if (shopNowBtn) {
    shopNowBtn.addEventListener('click', (e) => {
        e.preventDefault();

        const theHousesSection = document.getElementById('brands-banner');

        if (!theHousesSection) {
            return;
        }

        const yOffset = -100;

        window.scrollTo({
            top: theHousesSection.offsetTop + yOffset,
            behavior: 'smooth'
        });
    });
}

const hamburger = document.getElementById('hamburger');
const navMenu = document.getElementById('navMenu');

if (hamburger && navMenu) {
    hamburger.addEventListener('click', () => {
        navMenu.classList.toggle('active');
    });
}

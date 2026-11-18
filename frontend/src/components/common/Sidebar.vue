<template>
    <aside class="sidebar">

        <!-- EMP Branding -->
        <div class="sidebar-brand">
            <div class="brand-logo">E</div>
            <div class="brand-text">
                <h1>EMP</h1>
                <p>Examination Management Portal</p>
            </div>
        </div>

        <!-- Navigation Links -->
        <nav class="sidebar-nav">
            <RouterLink
                v-for="item in menuItems"
                v-bind:key="item.name"
                v-bind:to="item.path"
                active-class="active-link"
                class="nav-link"
            >
                <svg
                    class="nav-icon"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                >
                    <path
                        v-for="d in iconFor(item.name)"
                        v-bind:key="d"
                        v-bind:d="d"
                    />
                </svg>
                <span>{{ item.name }}</span>
            </RouterLink>
        </nav>

        <!-- Sidebar Footer -->
        <div class="sidebar-footer">
            <p>Study Smart.</p>
            <p>Excel Better.</p>
        </div>

    </aside>
</template>

<script setup>
defineProps({
    menuItems: {
        type: Array,
        required: true
    }
})

const icons = {
    'Dashboard': ['M3 3h7v7H3z', 'M14 3h7v7h-7z', 'M14 14h7v7h-7z', 'M3 14h7v7H3z'],
    'Home': ['M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z', 'M9 22V12h6v10'],
    'Students': ['M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2', 'M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', 'M23 21v-2a4 4 0 0 0-3-3.87', 'M16 3.13a4 4 0 0 1 0 7.75'],
    'Examiners': ['M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2', 'M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', 'M16 11l2 2 4-4'],
    'Courses': ['M4 19.5A2.5 2.5 0 0 1 6.5 17H20', 'M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z'],
    'Exams': ['M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z', 'M14 2v6h6', 'M16 13H8', 'M16 17H8'],
    'My Exams': ['M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z', 'M14 2v6h6', 'M16 13H8', 'M16 17H8'],
    'Exam Slots': ['M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20z', 'M12 6v6l4 2'],
    'Slots': ['M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20z', 'M12 6v6l4 2'],
    'Bookings': ['M19 4H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2z', 'M16 2v4', 'M8 2v4', 'M3 10h18'],
    'History': ['M3 12a9 9 0 1 0 3-6.7L3 8', 'M3 3v5h5', 'M12 7v5l4 2'],
    'Results': ['M18 20V10', 'M12 20V4', 'M6 20v-6'],
    'Profile': ['M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2', 'M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z'],
    'Centers': ['M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z', 'M12 13a3 3 0 1 0 0-6 3 3 0 0 0 0 6z']
}

const iconFor = (name) => icons[name] || icons['Dashboard']
</script>

<style scoped>
/* ---------- Main Sidebar ---------- */
.sidebar {
    width: 250px;
    height: 100vh;
    position: sticky;
    top: 0;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    padding: 24px 16px;
    color: white;

    /* same fixed image as the page, so both sides look like one picture */
    background-color: #0f172a;
    background-image:
        linear-gradient(180deg, rgba(15, 23, 42, 0.82), rgba(15, 23, 42, 0.66));
    background-position: center;
    background-size: cover;
    background-attachment: fixed;
    background-repeat: no-repeat;

    border-right: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: 6px 0 30px rgba(15, 23, 42, 0.25);
}

[data-role="admin"] .sidebar {
    background-image:
        linear-gradient(180deg, rgba(15, 23, 42, 0.82), rgba(15, 23, 42, 0.62)),
        url('/images/admin-bg.jpg');
}
[data-role="examiner"] .sidebar {
    background-image:
        linear-gradient(180deg, rgba(15, 23, 42, 0.82), rgba(15, 23, 42, 0.62)),
        url('/images/examiner-bg.jpg');
}
[data-role="student"] .sidebar {
    background-image:
        linear-gradient(180deg, rgba(30, 27, 75, 0.82), rgba(15, 23, 42, 0.62)),
        url('/images/student-bg.jpg');
}

/* ---------- Branding ---------- */
.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 6px 22px;
    margin-bottom: 22px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.14);
}

.brand-logo {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    font-weight: 800;
    background: linear-gradient(135deg, var(--accent, #2563eb), var(--accent-2, #4f46e5));
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.45);
    flex-shrink: 0;
}

.brand-text h1 {
    font-size: 22px;
    letter-spacing: 1px;
    line-height: 1.1;
}

.brand-text p {
    font-size: 11px;
    color: rgba(226, 232, 240, 0.8);
    margin-top: 3px;
    line-height: 1.3;
}

/* ---------- Navigation ---------- */
.sidebar-nav {
    display: flex;
    flex-direction: column;
    gap: 6px;
    overflow-y: auto;
    overflow-x: hidden;
}

.nav-link {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 14px;
    border-radius: 12px;
    color: rgba(226, 232, 240, 0.9);
    text-decoration: none;
    font-size: 14.5px;
    border: 1px solid transparent;
    transition: background 0.25s, transform 0.25s, color 0.25s, border-color 0.25s;
}

.nav-icon {
    width: 19px;
    height: 19px;
    flex-shrink: 0;
    opacity: 0.85;
}

.nav-link:hover {
    background: rgba(255, 255, 255, 0.12);
    border-color: rgba(255, 255, 255, 0.16);
    color: #fff;
    transform: translateX(4px);
}

.nav-link.active-link {
    background: linear-gradient(90deg, var(--accent, #2563eb), var(--accent-2, #4f46e5));
    color: #fff;
    font-weight: 600;
    box-shadow: 0 6px 20px rgba(37, 99, 235, 0.45);
}

.nav-link.active-link .nav-icon {
    opacity: 1;
}

/* ---------- Footer ---------- */
.sidebar-footer {
    margin-top: auto;
    padding: 14px 16px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: rgba(226, 232, 240, 0.85);
    font-size: 13px;
    line-height: 1.6;
}

/* ---------- Responsive ---------- */
@media (max-width: 768px) {
    .sidebar {
        width: 100%;
        height: auto;
        position: static;
        padding: 16px;
        background-attachment: scroll;
    }

    .sidebar-brand {
        padding-bottom: 14px;
        margin-bottom: 14px;
    }

    .sidebar-nav {
        flex-direction: row;
        flex-wrap: wrap;
    }

    .sidebar-footer {
        display: none;
    }
}
</style>
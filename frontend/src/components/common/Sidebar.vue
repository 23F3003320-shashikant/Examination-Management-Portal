
<template>
    <aside class="sidebar">

        <!-- EMP Branding -->
        <div class="sidebar-brand">
            <h1>EMP</h1>
            <p>Examination Management Portal</p>
        </div>

        <!-- Navigation Links -->
        <nav class="sidebar-nav">

            <RouterLink
                v-for="item in menuItems"
                v-bind:key="item.name"
                v-bind:to="item.path"
                v-slot="{ isActive }"
                custom
            >
                <RouterLink
                    v-bind:to="item.path"
                    v-bind:class="{ 'active-link': isActive }"
                >
                    {{ item.name }}
                </RouterLink>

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
</script>

<style scoped>
/* Main Sidebar */
.sidebar {
    width: 240px;
    min-height: 100vh;
    background: linear-gradient(180deg, #0f172a, #1e293b);
    box-shadow: 4px 0 20px rgba(15, 23, 42, 0.15);
    color: white;

    display: flex;
    flex-direction: column;

    padding: 24px 16px;
    flex-shrink: 0;
}

/* EMP Branding */
.sidebar-brand {
    margin-bottom: 40px;
}

.sidebar-brand h1 {
    font-size: 28px;
    margin-bottom: 5px;
}

.sidebar-brand p {
    font-size: 12px;
    color: #cbd5e1;
}

/* Navigation Links */
.sidebar-nav {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.sidebar-nav a {
    color: #cbd5e1;
    text-decoration: none;

    padding: 12px 14px;
    border-radius: 8px;

    transition: 0.3s;
}

/* Hover Effect */
.sidebar-nav a:hover {
    background-color: #1e293b;
    color: white;
    transform: translateX(4px);
}

/* Active Navigation Link */
.sidebar-nav a.active-link {
    background: linear-gradient(90deg, #2563eb, #3b82f6);
    box-shadow: 0 4px 14px rgba(37, 99, 235, 0.45);
    color: white;
}

/* Sidebar Footer */
.sidebar-footer {
    margin-top: auto;
    color: #94a3b8;
    font-size: 13px;
}

/* Responsive Design */
/* Responsive Design */
@media (max-width: 768px) {

    .sidebar {
        width: 100%;
        min-height: auto;
        box-sizing: border-box;
        padding: 16px;
    }

    .sidebar-brand {
        margin-bottom: 20px;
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

import './assets/global.css'
import './assets/auth.css'
import './assets/main.css'
import './assets/pages.css'


import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(router)

app.mount('#app')

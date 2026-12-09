import { defineStore } from "pinia";
import { ref } from 'vue';
import axios from 'axios';

const useProfileStore = defineStore('profileStore', () => {

    const isAuthenticated = ref(false);
    const userName = ref(null);
    const isOtpGood = ref(false); 
    const userRole = ref(0);
    const isSuperuser = ref(false);
    
    let otpTimer = null;

    async function fetchMe() {
        const r = await axios.get("/api/profile/me/");
        isAuthenticated.value = r.data.is_authenticated;
        userName.value = r.data.is_authenticated ? r.data.username : null;
        if (r.data.is_authenticated) {
            userRole.value = r.data.role;
            isSuperuser.value = r.data.is_superuser;
        }
    }

    async function login(username, password) {
        return axios.post('/api/profile/login/', {
            username: username,
            password: password,
        })
        .then(async () => {
            await fetchMe();
            return true;
        })
        .catch(() => {
            return false;
        });
    }

    async function logout() {
        await axios.post("/api/profile/logout/");
        await fetchMe();
        isOtpGood.value = false;
        if (otpTimer) clearTimeout(otpTimer);
    }
    
    async function checkOtpStatus() {
        const r = await axios.get('/api/profile/otp-status/');
        isOtpGood.value = r.data.otp_good;

        if (isOtpGood.value) {
            if (!otpTimer) {
                otpTimer = setTimeout(() => {
                    isOtpGood.value = false;
                    otpTimer = null;
                    alert("Время действия двойной аутентификации (6 минут) истекло. Пожалуйста, авторизуйтесь заново.");
                    window.location.reload(); 
                }, 360000); 
            }
        } else {
            if (otpTimer) {
                clearTimeout(otpTimer);
                otpTimer = null;
            }
        }
    }

    return {
        isAuthenticated,
        userName,
        isOtpGood,      
        userRole,
        isSuperuser,
        fetchMe,
        login,
        logout,
        checkOtpStatus, 
    }
})

export default useProfileStore;
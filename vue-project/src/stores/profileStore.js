import { defineStore } from "pinia";
import { ref } from 'vue';
import axios from 'axios';

const useProfileStore = defineStore('profileStore', () => {

    const isAuthenticated = ref(false);
    const userName = ref(null);
    const isOtpGood = ref(false); 

    async function fetchMe() {
        const r = await axios.get("/api/profile/me/");
        isAuthenticated.value = r.data.is_authenticated;
        userName.value = r.data.is_authenticated ? r.data.username : null;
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
        isOtpGood.value = false; // При выходе сбрасываем OTP
    }

    
    async function checkOtpStatus() {
        const r = await axios.get('/api/profile/otp-status/');
        isOtpGood.value = r.data.otp_good;
    }

    return {
        isAuthenticated,
        userName,
        isOtpGood,      
        fetchMe,
        login,
        logout,
        checkOtpStatus, 
    }
})

export default useProfileStore;
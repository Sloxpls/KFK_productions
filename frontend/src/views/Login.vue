<template>
  <div>
    <h2>Login</h2>
    <form @submit.prevent="login">
      <input v-model="username" placeholder="Username" />
      <input v-model="password" type="password" placeholder="Password" />
      <button type="submit">Login</button>
    </form>
    <p v-if="error" style="color: red">{{ error }}</p>
  </div>
</template>

<script lang="ts">
import { defineComponent, ref } from "vue";
import { useRouter } from "vue-router";
import api from "../services/api";

export default defineComponent({
  setup() {
    const username = ref("");
    const password = ref("");
    const error = ref("");
    const router = useRouter();

    const login = async () => {
      try {
        const res = await api.post("/auth/login/", {
          username: username.value,
          password: password.value,
        });
        localStorage.setItem("access_token", res.data.access);
        localStorage.setItem("refresh_token", res.data.refresh);
        router.push("/songs");
      } catch {
        error.value = "Invalid login.";
      }
    };

    return { username, password, error, login };
  },
});
</script>


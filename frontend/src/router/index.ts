import { createRouter, createWebHistory } from "vue-router";
import type { RouteRecordRaw } from "vue-router";

import Login from "../views/Login.vue";
import Songs from "../views/Songs.vue";
import Playlists from "../views/Playlists.vue";

const routes: Array<RouteRecordRaw> = [
  { path: "/login", name: "Login", component: Login },
  { path: "/songs", name: "Songs", component: Songs },
  { path: "/playlists", name: "Playlists", component: Playlists },
  { path: "/", redirect: "/login" },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;

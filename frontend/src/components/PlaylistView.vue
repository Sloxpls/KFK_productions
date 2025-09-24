<template>
  <div class="playlist-view">
    <h2>Playlist Songs</h2>
    <ul>
      <li v-for="s in playlistSongs" :key="s.id">
        {{ s.song.title }} - {{ s.song.spotify_upload_status }}
      </li>
    </ul>
  </div>
</template>

<script lang="ts">
import { defineComponent, ref, watch, onMounted } from "vue";
import api from "../services/api";
import type { PlaylistSong } from "../types/Playlist";

export default defineComponent({
props: {
  playlistId: {
    type: Number as () => number | null,
    default: null,
  },
},
  setup(props) {
    const playlistSongs = ref<PlaylistSong[]>([]);

    const fetchPlaylistSongs = async () => {
      if (!props.playlistId) return;
      const res = await api.get(`/playlists/${props.playlistId}/`);
      playlistSongs.value = res.data.songs;
    };

    watch(() => props.playlistId, fetchPlaylistSongs);
    onMounted(fetchPlaylistSongs);

    return { playlistSongs };
  },
});
</script>

<style scoped>
.playlist-view {
  flex: 1;
  padding: 10px;
}
</style>

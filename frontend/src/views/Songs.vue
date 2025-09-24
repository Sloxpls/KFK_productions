<template>
  <div class="songs-container">
    <div class="left-pane">
      <SongList :songs="displaySongs" :refreshSongs="fetchSongs" />
    </div>
    <div class="right-pane">
      <PlaylistManager
        :songs="songs"
        :selectedPlaylistId="selectedPlaylistId"
        :setSelectedPlaylistId="setSelectedPlaylistId"
      />
    </div>
  </div>
</template>

<script lang="ts">
import { defineComponent, ref, onMounted, computed, watch } from "vue";
import api from "../services/api";
import SongList from "../components/SongList.vue";
import PlaylistManager from "../components/PlaylistManager.vue";
import type { Song } from "../types/Song";

export default defineComponent({
  components: { SongList, PlaylistManager },
  setup() {
    const songs = ref<Song[]>([]);
    const selectedPlaylistId = ref<number | null>(null);
    const playlistSongIds = ref<Set<number>>(new Set());

    const fetchSongs = async () => {
      const res = await api.get<Song[]>("/songs/");
      songs.value = res.data;
    };

    const setSelectedPlaylistId = (id: number) => {
      selectedPlaylistId.value = id;
    };

    const fetchSelectedPlaylistSongs = async () => {
      if (!selectedPlaylistId.value) {
        playlistSongIds.value = new Set();
        return;
      }
      const res = await api.get(`/playlists/${selectedPlaylistId.value}/`);
      const ids = new Set<number>((res.data.songs || []).map((ps: any) => ps.song.id));
      playlistSongIds.value = ids;
    };

    const displaySongs = computed(() => {
      if (!selectedPlaylistId.value) return songs.value;
      return songs.value.filter((s) => playlistSongIds.value.has(s.id));
    });

    watch(selectedPlaylistId, () => {
      fetchSelectedPlaylistSongs();
    });

    onMounted(async () => {
      await fetchSongs();
    });

    return { songs, fetchSongs, selectedPlaylistId, setSelectedPlaylistId, displaySongs };
  },
});
</script>

<style scoped>
.songs-container {
  display: flex;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}

.left-pane {
  flex: 1 1 auto;
  padding: 2vh 2vw;
  overflow-y: auto;
}

.right-pane {
  width: 35vw;
  min-width: 25vw;
  max-width: 45vw;
  border-left: 0.3vh solid rgba(255,255,255,0.08);
  padding: 2vh 2vw;
  overflow-y: auto;
  background: rgba(255,255,255,0.02);
}
</style>

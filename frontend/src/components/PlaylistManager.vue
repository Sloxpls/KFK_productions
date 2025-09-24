<template>
  <div class="playlist-manager">
    <h2>Playlists</h2>

    <div class="filters">
      <input v-model="search" placeholder="Search title..." />
      <select v-model="statusFilter">
        <option value="">All statuses</option>
        <option v-for="opt in STATUS_OPTIONS" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
      </select>
      <label>
        Created from
        <input type="date" v-model="createdFrom" />
      </label>
      <label>
        to
        <input type="date" v-model="createdTo" />
      </label>
      <label>
        Uploaded to Spotify
        <select v-model="uploaded">
          <option value="any">Any</option>
          <option value="yes">Yes</option>
          <option value="no">No</option>
        </select>
      </label>
      <button @click="fetchPlaylists">Apply</button>
      <button @click="resetFilters">Reset</button>
    </div>

    <div class="create">
      <input v-model="newTitle" placeholder="New playlist title" />
      <button @click="createPlaylist">Create</button>
    </div>

    <ul class="pl-list">
      <li v-for="pl in playlists" :key="pl.id" class="pl-item">
        <div class="pl-header" @click="toggleExpand(pl)">
          <span class="arrow">{{ expanded[pl.id] ? '▼' : '▶' }}</span>
          <strong>{{ pl.title }}</strong>
          <span class="status-chip" :data-status="pl.status">{{ statusLabel(pl.status) }}</span>
        </div>

        <div v-if="expanded[pl.id]" class="pl-body">
          <div class="status-row">
            <label>Status:</label>
            <select :value="pl.status || ''" @change="e => changeStatus(pl, (e.target as HTMLSelectElement).value)">
              <option v-for="opt in STATUS_OPTIONS" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
            </select>
          </div>

          <div class="add-row">
            <select v-model="selectedSong[pl.id]">
              <option value="">Select song</option>
              <option v-for="song in songs" :key="song.id" :value="song.id">{{ song.title }}</option>
            </select>
            <button @click.stop="addSong(pl)">Add</button>
          </div>

          <ul class="song-list">
            <li v-for="ps in pl.songs" :key="ps.id">{{ ps.song.title }}</li>
          </ul>
        </div>
      </li>
    </ul>
  </div>
</template>

<script lang="ts">
import { defineComponent, ref, reactive, onMounted } from "vue";
import api from "../services/api";
import type { Playlist } from "../types/Playlist";
import type { Song } from "../types/Song";

export default defineComponent({
  props: {
    selectedPlaylistId: {
      type: Number as () => number | null,
      default: null,
    },
    setSelectedPlaylistId: Function,
    songs: {
      type: Array as () => Song[],
      default: () => [],
    },
  },

  setup(props) {
    const playlists = ref<Playlist[]>([]);
    const newTitle = ref("");
    const selectedSong = reactive<Record<number, number | "">>({});
    const expanded = reactive<Record<number, boolean>>({});

    const search = ref("");
    const statusFilter = ref("");
    const createdFrom = ref("");
    const createdTo = ref("");
    const uploaded = ref("any");

    const STATUS_OPTIONS = [
      { value: "work", label: "Work" },
      { value: "in_progress", label: "In progress" },
      { value: "redo_to_upload", label: "Redo to upload" },
      { value: "uploaded", label: "Uploaded" },
      { value: "not_for_upload", label: "Not for upload" },
    ];

    const statusLabel = (value?: string) => {
      const found = STATUS_OPTIONS.find(o => o.value === value);
      return found ? found.label : (value || "");
    };

    const buildParams = () => {
      const params: Record<string, any> = {};
      if (search.value) params.search = search.value;
      if (statusFilter.value) params.status = statusFilter.value;
      if (createdFrom.value) params["created_at__gte"] = createdFrom.value;
      if (createdTo.value) params["created_at__lte"] = createdTo.value;
      if (uploaded.value === "yes") params["uploaded_to_spotify_at__isnull"] = false;
      if (uploaded.value === "no") params["uploaded_to_spotify_at__isnull"] = true;
      return params;
    };

    const fetchPlaylists = async () => {
      const res = await api.get<Playlist[]>("/playlists/", { params: buildParams() });
      playlists.value = res.data;
    };

    const resetFilters = async () => {
      search.value = "";
      statusFilter.value = "";
      createdFrom.value = "";
      createdTo.value = "";
      uploaded.value = "any";
      await fetchPlaylists();
    };

    const createPlaylist = async () => {
      if (!newTitle.value) return;
      await api.post("/playlists/", { title: newTitle.value });
      newTitle.value = "";
      fetchPlaylists();
    };

    const toggleExpand = (pl: Playlist) => {
      expanded[pl.id] = !expanded[pl.id];
      props.setSelectedPlaylistId && props.setSelectedPlaylistId(pl.id);
    };

    const changeStatus = async (pl: Playlist, value: string) => {
      await api.patch(`/playlists/${pl.id}/`, { status: value });
      await fetchPlaylists();
    };

    const addSong = async (pl: Playlist) => {
      const songId = selectedSong[pl.id];
      if (!songId) return alert("Select a song");
      const updatedSongs = [...pl.songs.map((s) => s.song.id), songId];
      await api.patch(`/playlists/${pl.id}/`, { songs: updatedSongs });
      fetchPlaylists();
    };

    onMounted(fetchPlaylists);

    return { playlists, newTitle, selectedSong, expanded, STATUS_OPTIONS, statusLabel, createPlaylist, toggleExpand, changeStatus, addSong };
  },
});
</script>

<style scoped>
.playlist-manager {
  width: 100%;
  height: 100%;
  padding: 2vh 1.5vw;
  color: #e5e7eb;
}
.playlist-manager h2 {
  margin-bottom: 2vh;
}
.pl-list {
  max-height: 70vh;
  overflow-y: auto;
  list-style: none;
  padding: 0;
}
.pl-item {
  border: 1px solid rgba(255,255,255,0.12);
  border-radius: 8px;
  margin-bottom: 10px;
  background: rgba(255,255,255,0.04);
}
.pl-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  cursor: pointer;
}
.arrow { width: 16px; display: inline-block; }
.status-chip {
  margin-left: auto;
  font-size: 12px;
  opacity: 0.9;
}
.pl-body {
  padding: 10px 12px 12px;
}
.status-row, .add-row { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.song-list { list-style: none; padding-left: 18px; }
</style>

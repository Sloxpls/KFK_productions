<template>
  <div class="playlist-manager">
    <h2>Playlists</h2>

    <div class="filters">
      <input v-model="search" placeholder="Search title..." />
      <select v-model="status">
        <option value="">All statuses</option>
        <option value="work">Work</option>
        <option value="in_progress">In progress</option>
        <option value="redo_to_upload">Redo to upload</option>
        <option value="uploaded">Uploaded</option>
        <option value="not_for_upload">Not for upload</option>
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

    <form @submit.prevent="createPlaylist" class="create-playlist-form">
      <input v-model="newTitle" placeholder="New playlist title" />
      <label class="file-input">
        <input type="file" accept="image/*" @change="onNewImageChange" />
        Choose cover
      </label>
      <button type="submit">Create</button>
    </form>

    <ul class="playlist-list">
      <li v-for="pl in playlists" :key="pl.id" class="playlist-item">
        <div class="cover">
          <img v-if="pl.album_image_url" :src="pl.album_image_url" alt="cover" />
          <div v-else class="placeholder">No cover</div>
          <label class="file-input small">
            <input type="file" accept="image/*" @change="e => onChangePlaylistImage(pl, (e.target as HTMLInputElement).files?.[0] || null)" />
            Change
          </label>
        </div>
        <div class="details">
          <div class="title">{{ pl.title }}</div>
          <div class="meta">
            <span>Created: {{ formatDate(pl.created_at) }}</span>
            <span>Uploaded: {{ pl.uploaded_to_spotify_at ? formatDate(pl.uploaded_to_spotify_at) : '—' }}</span>
            <span>Status: {{ pl.status }}</span>
          </div>

          <div class="add-song">
            <select v-model="selectedSong[pl.id]">
              <option value="">Select song</option>
              <option v-for="song in songs" :key="song.id" :value="song.id">
                {{ song.title }}
              </option>
            </select>
            <button @click="addSongToPlaylist(pl)">Add</button>
          </div>

          <ul class="song-list">
            <li v-for="s in pl.songs" :key="s.song.id">
              {{ s.song.title }}
            </li>
          </ul>
        </div>
      </li>
    </ul>
  </div>
</template>

<script lang="ts">
import { defineComponent, ref, reactive, onMounted } from "vue";
import api from "../services/api";
import type { Playlist, Song } from "../types";

export default defineComponent({
  props: {
    songs: Array as () => Song[],
  },
  setup(props) {
    const playlists = ref<Playlist[]>([]);
    const newTitle = ref("");
    const newImageFile = ref<File | null>(null);
    const selectedSong = reactive<Record<number, number | "">>({});

    const search = ref("");
    const status = ref("");
    const createdFrom = ref("");
    const createdTo = ref("");
    const uploaded = ref("any");

    const buildParams = () => {
      const params: Record<string, any> = {};
      if (search.value) params.search = search.value;
      if (status.value) params.status = status.value;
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
      status.value = "";
      createdFrom.value = "";
      createdTo.value = "";
      uploaded.value = "any";
      await fetchPlaylists();
    };

    const onNewImageChange = (e: Event) => {
      const input = e.target as HTMLInputElement;
      newImageFile.value = input.files && input.files[0] ? input.files[0] : null;
    };

    const createPlaylist = async () => {
      if (!newTitle.value) return;
      const maybeForm = new FormData();
      maybeForm.append("title", newTitle.value);
      if (newImageFile.value) {
        maybeForm.append("album_image", newImageFile.value);
      }
      await api.post("/playlists/", newImageFile.value ? maybeForm : { title: newTitle.value });
      newTitle.value = "";
      newImageFile.value = null;
      await fetchPlaylists();
    };

    const addSongToPlaylist = async (playlist: Playlist) => {
      const songId = selectedSong[playlist.id];
      if (!songId) return alert("Select a song first!");

      const updatedSongs = [
        ...playlist.songs.map((s) => s.song.id),
        songId,
      ];

      await api.patch(`/playlists/${playlist.id}/`, { songs: updatedSongs });
      await fetchPlaylists();
    };

    const onChangePlaylistImage = async (playlist: Playlist, file: File | null) => {
      if (!file) return;
      const form = new FormData();
      form.append("album_image", file);
      await api.patch(`/playlists/${playlist.id}/`, form);
      await fetchPlaylists();
    };

    const formatDate = (val?: string | null) => {
      if (!val) return "";
      return new Date(val).toLocaleString();
    };

    onMounted(fetchPlaylists);

    return {
      playlists, newTitle, newImageFile, selectedSong,
      search, status, createdFrom, createdTo, uploaded,
      onNewImageChange, createPlaylist, addSongToPlaylist, onChangePlaylistImage, fetchPlaylists, resetFilters, formatDate,
    };
  },
});
</script>

<style scoped>
.playlist-manager {
  width: 100%;
}

.filters {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 12px;
}

.create-playlist-form {
  display: flex;
  gap: 10px;
  align-items: center;
}

.file-input {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  background: #eef2ff;
  color: #3730a3;
  border-radius: 6px;
  cursor: pointer;
}
.file-input input[type="file"] {
  display: none;
}
.file-input.small {
  padding: 6px 8px;
  font-size: 12px;
}

.playlist-list {
  list-style: none;
  padding-left: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.playlist-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  background: #fff;
}

.cover {
  width: 72px;
  flex: 0 0 72px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  align-items: center;
}
.cover img, .cover .placeholder {
  width: 72px;
  height: 72px;
  border-radius: 8px;
  object-fit: cover;
  background: #f1f5f9;
  display: block;
}
.cover .placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  color: #64748b;
  font-size: 12px;
}

.details {
  flex: 1;
}
.details .title {
  font-weight: 600;
  margin-bottom: 6px;
}
.details .meta {
  display: flex;
  gap: 12px;
  color: #475569;
  font-size: 12px;
  margin-bottom: 8px;
}
.add-song {
  display: flex;
  gap: 8px;
  margin-bottom: 8px;
}
.song-list {
  list-style: none;
  padding-left: 0;
}
</style>

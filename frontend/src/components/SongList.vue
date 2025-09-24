<template>
  <div class="song-list">
    <h2>Songs</h2>

    <!-- Upload new song (above search) -->
    <form @submit.prevent="createSong" class="upload-form">
      <input v-model="newTitle" placeholder="Song title" />
      <textarea v-model="newLyrics" placeholder="Optional lyrics for auto video" rows="3"></textarea>
      <label class="file-input">
        <input type="file" accept="audio/*" @change="onFileChange" />
        Choose file
      </label>
      <button type="submit">Upload</button>
    </form>

    <input v-model="search" placeholder="Search by title" />
    <select v-model="filterStatus">
      <option value="">All statuses</option>
      <option v-for="opt in STATUS_OPTIONS" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
    </select>

    <ul>
      <li v-for="song in filteredSongs" :key="song.id">
        <strong>{{ song.title }}</strong> - {{ statusLabel(song.spotify_upload_status) }}

        <!-- Inline Edit -->
        <button @click="editSong(song)">Edit</button>

        <!-- Stream / Download -->
        <audio v-if="song.file_url" controls :src="song.file_url"></audio>
        <a v-if="song.file_url" :href="song.file_url" download>Download audio</a>

        <!-- Generated Vertical Video -->
        <div v-if="song.video_url" class="video-vertical">
          <video :src="song.video_url" controls playsinline></video>
          <div class="video-actions">
            <a :href="song.video_url" download>Download video</a>
          </div>
          <small v-if="song.video_prompt">Prompt: {{ song.video_prompt }}</small>
        </div>

        <!-- Attach/Replace file for dummy or missing-file songs -->
        <label class="file-input small" v-if="!song.file_url || song.is_empty">
          <input type="file" accept="audio/*" @change="e => onAttachFile(song, (e.target as HTMLInputElement).files?.[0] || null)" />
          {{ song.file_url ? 'Replace file' : 'Upload file' }}
        </label>
      </li>
    </ul>

    <!-- Edit Modal -->
    <div v-if="editingSong" class="modal">
      <h3>Edit Song</h3>
      <input v-model="editingSong.title" placeholder="Title" />
      <select v-model="editingSong.spotify_upload_status">
        <option v-for="opt in STATUS_OPTIONS" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
      </select>
      <button @click="saveEdit">Save</button>
      <button @click="editingSong = null">Cancel</button>
    </div>
  </div>
</template>

<script lang="ts">
import { defineComponent, ref, computed } from "vue";
import api from "../services/api";
import type { Song } from "../types/Song";

export default defineComponent({
props: {
  songs: {
    type: Array as () => Song[],
    default: () => [],
  },
  refreshSongs: Function,
},

  setup(props) {
    const search = ref("");
    const filterStatus = ref("");
    const editingSong = ref<Song | null>(null);

    const newTitle = ref("");
    const newLyrics = ref("");
    const newFile = ref<File | null>(null);

    const STATUS_OPTIONS = [
      { value: "not_uploaded", label: "Not uploaded to Spotify" },
      { value: "pending", label: "Pending upload" },
      { value: "uploaded", label: "Uploaded to Spotify" },
      { value: "failed", label: "Upload failed" },
    ];

    const statusLabel = (value: string) => {
      const found = STATUS_OPTIONS.find(o => o.value === value);
      return found ? found.label : value;
    };

    const onFileChange = (e: Event) => {
      const input = e.target as HTMLInputElement;
      newFile.value = input.files && input.files[0] ? input.files[0] : null;
    };

    const createSong = async () => {
      if (!newTitle.value) return;
      if (newFile.value) {
        const form = new FormData();
        form.append("title", newTitle.value);
        if (newLyrics.value) form.append("lyrics", newLyrics.value);
        form.append("file", newFile.value);
        await api.post("/songs/", form);
      } else {
        // Create a dummy/placeholder song without a file
        const payload: any = { title: newTitle.value, is_empty: true };
        if (newLyrics.value) payload.lyrics = newLyrics.value;
        await api.post("/songs/", payload);
      }
      newTitle.value = "";
      newLyrics.value = "";
      newFile.value = null;
      props.refreshSongs && props.refreshSongs();
    };

    const filteredSongs = computed(() => {
      return props.songs
        .filter((s) => !filterStatus.value || s.spotify_upload_status === filterStatus.value)
        .filter((s) => !search.value || s.title.toLowerCase().includes(search.value.toLowerCase()));
    });

    const editSong = (song: Song) => {
      editingSong.value = { ...song };
    };

    const saveEdit = async () => {
      if (!editingSong.value) return;
      await api.patch(`/songs/${editingSong.value.id}/`, {
        title: editingSong.value.title,
        spotify_upload_status: editingSong.value.spotify_upload_status,
      });
      editingSong.value = null;
      props.refreshSongs && props.refreshSongs();
    };

    const onAttachFile = async (song: Song, file: File | null) => {
      if (!file) return;
      const form = new FormData();
      form.append("file", file);
      await api.patch(`/songs/${song.id}/`, form);
      props.refreshSongs && props.refreshSongs();
    };

    return { search, filterStatus, filteredSongs, editingSong, editSong, saveEdit, onAttachFile, newTitle, newFile, onFileChange, createSong, STATUS_OPTIONS, statusLabel };
  },
});
</script>

<style scoped>
.song-list {
  flex: 1;
}
.modal {
  background: white;
  padding: 15px;
  border: 1px solid #ccc;
  position: absolute;
  top: 50px;
  left: 50px;
}
.video-vertical {
  width: 270px; /* 270x480 maintains 9:16 */
  max-width: 100%;
}
.video-vertical video {
  width: 100%;
  aspect-ratio: 9/16;
  background: #000;
  display: block;
}
.video-actions {
  margin: 4px 0 8px;
}
</style>

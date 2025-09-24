import type { Song } from "./Song";


export interface PlaylistSong {
  id: number;
  song: Song;
}

export interface Playlist {
  id: number;
  title: string;
  status?: string;
  created_at?: string;
  uploaded_to_spotify_at?: string | null;
  album_image_url?: string | null;
  songs: PlaylistSong[];
}

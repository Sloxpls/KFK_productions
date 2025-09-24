export interface Song {
  id: number;
  title: string;
  spotify_upload_status: "not_uploaded" | "pending" | "uploaded" | "failed";
  spotify_uri?: string;
  file?: string | null;
  file_url?: string | null;
  is_empty?: boolean;
  uploaded_at?: string;
  uploaded_to_spotify_at?: string | null;
}

export interface PlaylistSong {
  id: number;
  song: Song;
  order?: number;
  added_at?: string;
}

export interface Playlist {
  id: number;
  title: string;
  created_at?: string;
  status?: string;
  uploaded_to_spotify_at?: string | null;
  album_image_url?: string | null;
  songs: PlaylistSong[];
}

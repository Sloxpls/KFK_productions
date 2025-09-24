export interface Song {
  id: number;
  title: string;
  lyrics?: string | null;
  spotify_upload_status: string;
  spotify_uri?: string;
  file?: string | null;
  file_url?: string | null;
  is_empty?: boolean;
  uploaded_at?: string;
  uploaded_to_spotify_at?: string | null;
  video_prompt?: string | null;
  video_url?: string | null;
}

import os
from rest_framework import serializers
from .models import Song, Playlist, PlaylistSong

class SongSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField(read_only=True)
    video_url = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Song
        fields = [
            'id', 'title', 'lyrics', 'spotify_upload_status', 'spotify_uri',
            'file', 'file_url', 'is_empty', 'uploaded_at', 'uploaded_to_spotify_at',
            'video_prompt', 'video_url'
        ]
        extra_kwargs = {
            'file': {'write_only': True, 'required': False, 'allow_null': True},
            'is_empty': {'required': False},
            'lyrics': {'required': False, 'allow_null': True},
            'video_prompt': {'read_only': True},
        }

    def get_file_url(self, obj):
        request = self.context.get("request")
        if obj.file:
            return request.build_absolute_uri(obj.file.url)
        return None

    def get_video_url(self, obj):
        request = self.context.get("request")
        if getattr(obj, 'video_file', None):
            return request.build_absolute_uri(obj.video_file.url)
        return None

    def _maybe_generate_video(self, song: Song):
        # If lyrics exist and no video yet, attempt generation synchronously
        lyrics = song.lyrics
        if lyrics and not song.video_file:
            try:
                from .video_generation import generate_video_for_lyrics
                audio_path = song.file.path if song.file else None
                prompt, video_path = generate_video_for_lyrics(lyrics, song.title, audio_path)
                # Save prompt and attach file
                song.video_prompt = prompt
                # Attach the generated file to FileField
                from django.core.files import File
                with open(video_path, 'rb') as f:
                    song.video_file.save(os.path.basename(video_path), File(f), save=False)
                song.save()
            except Exception:
                # Silently ignore generation errors; keep API responsive
                pass

    def create(self, validated_data):
        # Automatically mark as empty if no file is provided
        file = validated_data.get('file')
        if not file:
            validated_data['is_empty'] = True
        else:
            validated_data['is_empty'] = validated_data.get('is_empty', False)
        song = super().create(validated_data)
        self._maybe_generate_video(song)
        return song

    def update(self, instance, validated_data):
        # If file is added later, clear is_empty
        file = validated_data.get('file', serializers.empty)
        if file is not serializers.empty:
            if file:
                validated_data['is_empty'] = False
            else:
                # explicitly setting file to None keeps placeholder
                validated_data['is_empty'] = True
        song = super().update(instance, validated_data)
        # If lyrics were added/changed and no video exists, try generating
        self._maybe_generate_video(song)
        return song


class PlaylistSongSerializer(serializers.ModelSerializer):
    song = SongSerializer(read_only=True)

    class Meta:
        model = PlaylistSong
        fields = ['id', 'song']

class PlaylistSerializer(serializers.ModelSerializer):
    songs = PlaylistSongSerializer(source='playlistsong_set', many=True, read_only=True)
    album_image_url = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Playlist
        fields = [
            'id', 'title', 'status', 'created_at', 'uploaded_to_spotify_at',
            'album_image_url', 'songs', 'album_image'
        ]
        extra_kwargs = {
            'album_image': {'write_only': True, 'required': False, 'allow_null': True}
        }

    def get_album_image_url(self, obj):
        request = self.context.get("request")
        if obj.album_image:
            return request.build_absolute_uri(obj.album_image.url)
        return None

    def create(self, validated_data):
        songs_data = validated_data.pop("playlistsong_set", [])
        playlist = Playlist.objects.create(**validated_data)
        for i, song_data in enumerate(songs_data):
            PlaylistSong.objects.create(
                playlist=playlist,
                song=song_data["song"],
                order=i,
            )
        return playlist

    def update(self, instance, validated_data):
        songs_data = validated_data.pop("playlistsong_set", None)
        instance.title = validated_data.get("title", instance.title)
        # allow updating album_image
        if 'album_image' in validated_data:
            instance.album_image = validated_data.get('album_image')
        if 'status' in validated_data:
            instance.status = validated_data.get('status')
        if 'uploaded_to_spotify_at' in validated_data:
            instance.uploaded_to_spotify_at = validated_data.get('uploaded_to_spotify_at')
        instance.save()
        if songs_data is not None:
            instance.playlistsong_set.all().delete()
            for i, song_data in enumerate(songs_data):
                PlaylistSong.objects.create(
                    playlist=instance,
                    song=song_data["song"],
                    order=i,
                )
        return instance

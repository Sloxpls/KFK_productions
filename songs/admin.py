from django.contrib import admin
from .models import Song, Playlist, PlaylistSong

@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ('title', 'spotify_upload_status', 'spotify_uri', 'uploaded_at')
    list_filter = ('spotify_upload_status',)
    search_fields = ('title', 'spotify_uri')

class PlaylistSongInline(admin.TabularInline):
    model = PlaylistSong
    extra = 1
    fields = ('song', 'order')

@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    readonly_fields = ()
    fields = ('title', 'album_image', 'created_at')
    inlines = [PlaylistSongInline]
